from django.urls import path
from . import views
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView
from .views import ProductListCreateView, ProductDetailView, OrderListCreateView, RegisterUserView, login_user, register_user

urlpatterns = [
    path("register/", RegisterUserView.as_view(), name="register"),
    path("register/", register_user, name="register"),

    path('login/', login_user, name='login'),

    # 🛍 Product Endpoints
    path('products/', views.ProductListCreateView.as_view(), name='product-list'),
    path('products/<int:pk>/', views.ProductDetailView.as_view(), name='product-detail'),

    # 🛒 Cart Endpoints
    path('cart/', views.CartListCreateView.as_view(), name='cart'),
    path('cart/<int:pk>/', views.CartDeleteView.as_view(), name='cart-delete'),

    # 🧾 Order Endpoints
    path('orders/', views.OrderListCreateView.as_view(), name='orders'),
    path('orders/<int:order_id>/status/', views.update_order_status, name='order-status'),

    # 💳 Payment Endpoints
    path('create-payment/', views.create_payment_order, name='create-payment'),
    path('verify-payment/', views.verify_payment, name='verify-payment'),

    path('api/token/', TokenObtainPairView.as_view(), name='token_obtain_pair'),
    path('api/token/refresh/', TokenRefreshView.as_view(), name='token_refresh'),
]


urlpatterns += [
    path('products/', ProductListCreateView.as_view(), name='product-list'),
    path('products/<int:pk>/', ProductDetailView.as_view(), name='product-detail'),
     path('token/', TokenObtainPairView.as_view(), name='token_obtain_pair'),
    path('token/refresh/', TokenRefreshView.as_view(), name='token_refresh'),

]