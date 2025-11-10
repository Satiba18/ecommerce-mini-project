from django.contrib import admin
from .models import User, Product, Order, OrderItem, ShippingAddress

# -----------------------------
# USER ADMIN
# -----------------------------
@admin.register(User)
class UserAdmin(admin.ModelAdmin):
    list_display = ('username', 'email', 'role', 'is_active', 'is_staff')
    list_filter = ('role', 'is_active', 'is_staff')
    search_fields = ('username', 'email')

# -----------------------------
# PRODUCT ADMIN
# -----------------------------
@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ('name', 'price', 'stock', 'created_at')
    list_filter = ('created_at',)
    search_fields = ('name', 'description')
    # prepopulated_fields = {'slug': ('name',)}  # auto-create slug from name

# -----------------------------
# INLINE ORDER ITEMS
# -----------------------------
class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0

# -----------------------------
# ORDER ADMIN
# -----------------------------
@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ['id', 'user', 'status', 'total_amount']
    list_filter = ('status', 'created_at')
    search_fields = ('user__username',)
    inlines = [OrderItemInline]

# -----------------------------
# SHIPPING ADDRESS ADMIN
# -----------------------------
@admin.register(ShippingAddress)
class ShippingAddressAdmin(admin.ModelAdmin):
    list_display = ('order', 'city', 'country', 'postal_code')
    search_fields = ('order__user__username', 'city', 'country')
