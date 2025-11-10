from django.shortcuts import render
from django.views.decorators.csrf import csrf_exempt
from django.utils.decorators import method_decorator
from django.http import JsonResponse
from rest_framework import generics, status, permissions
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated, AllowAny
from rest_framework.response import Response
from decimal import Decimal, ROUND_HALF_UP
from django.contrib.auth.models import User
from django.contrib.auth import authenticate, login, logout, get_user_model
from rest_framework import generics
import json
import razorpay
import hmac, hashlib
from django.conf import settings
from .models import Cart, Order, OrderItem, Product, Payment
from .serializers import (
    CartSerializer, RegisterSerializer, ProductSerializer, OrderSerializer, UserSerializer
)
from django.contrib.auth import get_user_model

User = get_user_model()

# Initialize Razorpay client globally
client = razorpay.Client(auth=(settings.RAZORPAY_KEY_ID, settings.RAZORPAY_KEY_SECRET))

# ----------------------
# USER REGISTRATION
# ----------------------
@api_view(['POST'])
def register_user(request):
    serializer = RegisterSerializer(data=request.data)
    if serializer.is_valid():
        serializer.save()
        return Response({'message': 'User registered successfully!'}, status=status.HTTP_201_CREATED)
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

# ----------------------
# PRODUCTS CRUD
# ----------------------
class ProductListCreateView(generics.ListCreateAPIView):
    queryset = Product.objects.all().order_by('-created_at')
    serializer_class = ProductSerializer

    def get_permissions(self):
        if self.request.method == 'POST':
            return [permissions.IsAdminUser()]
        return [permissions.AllowAny()]

    def perform_create(self, serializer):
        serializer.save()


class ProductDetailView(generics.RetrieveUpdateDestroyAPIView):
    queryset = Product.objects.all()
    serializer_class = ProductSerializer

    def get_permissions(self):
        if self.request.method in ['PUT', 'DELETE']:
            return [permissions.IsAdminUser()]
        return [permissions.AllowAny()]
    
class RegisterUserView(generics.CreateAPIView):
    queryset = User.objects.all()
    serializer_class = UserSerializer
    permission_classes = [AllowAny]

    def post(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response({"message": "User registered successfully"}, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


# ----------------------
# UTILITY FUNCTIONS
# ----------------------
def rupees_to_paise(rupees: Decimal | float | str | int) -> int:
    """Convert rupees to paise safely."""
    amt = Decimal(str(rupees)).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
    paise = int(amt * 100)
    return max(paise, 100)  # minimum ₹1.00


def cart_total_paise(cart_items):
    """Calculate total in paise from cart items."""
    total = sum(Decimal(i["price"]) * int(i["qty"]) for i in cart_items)
    return rupees_to_paise(total)


# ----------------------
# CART
# ----------------------
class CartListCreateView(generics.ListCreateAPIView):
    queryset = Cart.objects.all()
    serializer_class = CartSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return Cart.objects.filter(user=self.request.user)

    def perform_create(self, serializer):
        # Assign a dummy user (first user or create one)
        # user, _ = User.objects.get_or_create(username="testuser")
        serializer.save(user=self.request.user)


class CartDeleteView(generics.DestroyAPIView):
    queryset = Cart.objects.all()
    permission_classes = [permissions.IsAuthenticated]
    serializer_class = CartSerializer

    def get_queryset(self):
        return Cart.objects.filter(user=self.request.user)
    
class CartCreateView(generics.CreateAPIView):
    permission_classes = [AllowAny]


# ----------------------
# ORDERS
# ----------------------
class OrderListCreateView(generics.ListCreateAPIView):
    queryset = Order.objects.all()
    serializer_class = OrderSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return Order.objects.filter(user=self.request.user)

    def perform_create(self, serializer):
        cart_items = Cart.objects.filter(user=self.request.user)

        if not cart_items.exists():
            raise ValueError("Cart is empty!")

        total = sum(item.product.price * item.quantity for item in cart_items)
        order = serializer.save(user=self.request.user, total_amount=total)

        for item in cart_items:
            OrderItem.objects.create(
                order=order,
                product=item.product,
                quantity=item.quantity,
                price=item.product.price
            )

        cart_items.delete()


@api_view(['PUT'])
@permission_classes([IsAuthenticated])
def update_order_status(request, order_id):
    """Admin can update order status."""
    user = request.user
    if not user.is_staff:
        return Response({'error': 'Forbidden'}, status=status.HTTP_403_FORBIDDEN)

    try:
        order = Order.objects.get(id=order_id)
    except Order.DoesNotExist:
        return Response({'error': 'Order not found'}, status=status.HTTP_404_NOT_FOUND)

    status_value = request.data.get('status')
    order.status = status_value
    order.save()
    return Response({'success': True, 'order': OrderSerializer(order).data})


# ----------------------
# PAYMENT
# ----------------------
@api_view(['POST'])
@permission_classes([permissions.AllowAny])
def create_payment_order(request):
    """
    Create Razorpay payment order for an existing order.
    """
    try:
        order_id = request.data.get('order_id')
        order = Order.objects.get(id=order_id)

        amount_paise = int(order.total_amount * 100)

        if amount_paise < 100:
            return Response(
            {"error": "Order amount must be at least ₹1.00"},
            status=status.HTTP_400_BAD_REQUEST)

        payment_data = {
    "amount": amount_paise,
    "currency": "INR",
    "receipt": f"order_rcpt_{order.id}"
}

        razorpay_order = client.order.create(data=payment_data)

        Payment.objects.create(
            order=order,
            amount=order.total_amount,
            razorpay_order_id=razorpay_order['id'],
            status='PENDING'
        )

        return Response({
            "razorpay_order_id": razorpay_order['id'],
            "razorpay_key_id": settings.RAZORPAY_KEY_ID,
            "amount": order.total_amount,
            "currency": "INR",
            "order_id": order.id
        }, status=status.HTTP_201_CREATED)

    except Order.DoesNotExist:
        return Response({"error": "Order not found"}, status=status.HTTP_404_NOT_FOUND)


@api_view(['POST'])
@permission_classes([permissions.AllowAny])
def verify_payment(request):
    """
    Verify Razorpay payment signature and update order/payment status.
    """
    data = request.data
    try:
        razorpay_order_id = data.get('razorpay_order_id')
        razorpay_payment_id = data.get('razorpay_payment_id')
        razorpay_signature = data.get('razorpay_signature')

        payment = Payment.objects.get(razorpay_order_id=razorpay_order_id)

        generated_signature = hmac.new(
            bytes(settings.RAZORPAY_KEY_SECRET, 'utf-8'),
            bytes(f"{razorpay_order_id}|{razorpay_payment_id}", 'utf-8'),
            hashlib.sha256
        ).hexdigest()

        if generated_signature == razorpay_signature:
            payment.status = "SUCCESS"
            payment.razorpay_payment_id = razorpay_payment_id
            payment.razorpay_signature = razorpay_signature
            payment.save()

            payment.order.status = "PAID"
            payment.order.save()

            return Response({"message": "Payment verified successfully"}, status=status.HTTP_200_OK)
        else:
            payment.status = "FAILED"
            payment.save()
            return Response({"message": "Invalid signature"}, status=status.HTTP_400_BAD_REQUEST)

    except Payment.DoesNotExist:
        return Response({"error": "Payment not found"}, status=status.HTTP_404_NOT_FOUND)


@csrf_exempt
@api_view(['POST'])
@csrf_exempt
def register_user(request):
    if request.method == "POST":
        try:
            data = json.loads(request.body)
            username = data.get("username")
            email = data.get("email")
            password = data.get("password")

            if not username or not password:
                return JsonResponse({"error": "Username and password required"}, status=400)

            if User.objects.filter(username=username).exists():
                return JsonResponse({"error": "Username already exists"}, status=400)

            # ✅ Hashes password automatically
            user = User.objects.create_user(username=username, email=email, password=password)
            user.save()

            return JsonResponse({"message": "✅ Registration successful"}, status=201)
        except Exception as e:
            print("Registration error:", e)
            return JsonResponse({"error": "Registration failed"}, status=500)
    else:
        return JsonResponse({"error": "Invalid request method"}, status=405)
    
@csrf_exempt
def login_user(request):
    if request.method == "POST":
        try:
            data = json.loads(request.body)
            username = data.get("username")
            password = data.get("password")

            if not username or not password:
                return JsonResponse({"error": "Username and password required"}, status=400)

            user = authenticate(username=username, password=password)
            if user is not None:
                login(request, user)
                return JsonResponse({"message": "Login successful!"}, status=200)
            else:
                return JsonResponse({"error": "Invalid credentials"}, status=401)

        except Exception as e:
            return JsonResponse({"error": str(e)}, status=500)

    return JsonResponse({"error": "Invalid request method"}, status=405)