from django.contrib import admin
from .models import Product, Order, OrderItem, Payment, AdminNotification, StockSnapshot, User

admin.site.register(User)

@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ('id', 'sku', 'name', 'current_stock', 'unit_price_retail', 'unit_price_wholesale')
    search_fields = ('name', 'sku')

class OrderItemInline(admin.TabularInline):
    model = OrderItem
    readonly_fields = ('unit_price',)
    extra = 0

@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ('id', 'order_type', 'status', 'total_amount', 'created_at')
    inlines = [OrderItemInline]

@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):
    list_display = ('id', 'order', 'provider', 'status', 'amount', 'created_at')

@admin.register(AdminNotification)
class AdminNotificationAdmin(admin.ModelAdmin):
    list_display = ('id', 'order', 'order_type', 'delivered', 'created_at')

@admin.register(StockSnapshot)
class StockSnapshotAdmin(admin.ModelAdmin):
    list_display = ('id', 'product', 'date', 'quantity')
