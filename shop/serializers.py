from rest_framework import serializers
from .models import Product, Order, OrderItem, Payment, AdminNotification, User
from django.db import transaction
from django.shortcuts import get_object_or_404

class ProductSerializer(serializers.ModelSerializer):
    class Meta:
        model = Product
        fields = ['id', 'sku', 'name', 'description', 'category', 'unit_price_retail', 'unit_price_wholesale', 'current_stock']


class OrderItemSerializer(serializers.ModelSerializer):
    product = ProductSerializer(read_only=True)
    product_id = serializers.IntegerField(write_only=True)
    line_total = serializers.SerializerMethodField()

    class Meta:
        model = OrderItem
        fields = ['id', 'product', 'product_id', 'unit_price', 'qty', 'line_total']
        read_only_fields = ['line_total']

    def get_line_total(self, obj):
        return obj.unit_price * obj.qty

    def create(self, validated_data):
        product_id = validated_data.pop('product_id')
        product = get_object_or_404(Product, pk=product_id)
        # unit_price will be set by OrderSerializer.create depending on order type
        validated_data['product'] = product
        return super().create(validated_data)


class OrderSerializer(serializers.ModelSerializer):
    items = OrderItemSerializer(many=True, write_only=True)
    items_read = OrderItemSerializer(source='items', many=True, read_only=True)

    class Meta:
        model = Order
        fields = ['id', 'customer', 'order_type', 'status', 'customer_name_for_receipt', 'business_name', 'phone', 'location_text', 'total_amount', 'items', 'items_read', 'created_at']
        read_only_fields = ['status', 'total_amount', 'created_at']

    def create(self, validated_data):
        items_data = validated_data.pop('items', [])
        with transaction.atomic():
            order = Order.objects.create(**validated_data)
            total = 0
            for item in items_data:
                product = Product.objects.select_for_update().get(pk=item['product_id'])
                qty = int(item['qty'])
                if product.current_stock < qty:
                    raise serializers.ValidationError({"stock": f"Not enough stock for {product.name}. Available {product.current_stock}"})
                product.current_stock -= qty
                product.save()
                unit_price = product.unit_price_wholesale if order.order_type == 'wholesale' else product.unit_price_retail
                oi = OrderItem.objects.create(order=order, product=product, unit_price=unit_price, qty=qty)
                total += unit_price * qty
            order.total_amount = total
            if order.order_type == 'retail':
                order.status = 'pending_payment'
            else:
                order.status = 'pending_verification'
            order.save()
            AdminNotification.objects.create(order=order, order_type=order.order_type, message=f"New {order.order_type} order #{order.id} - UGX {order.total_amount}")
            return order


class PaymentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Payment
        fields = ['id', 'order', 'provider', 'provider_reference', 'amount', 'status', 'created_at']


class AdminNotificationSerializer(serializers.ModelSerializer):
    class Meta:
        model = AdminNotification
        fields = ['id', 'order', 'order_type', 'message', 'delivered', 'created_at']
