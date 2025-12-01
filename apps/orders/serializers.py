from rest_framework import serializers
from .models import Order, OrderItem
from apps.products.models import Product


class OrderItemSerializer(serializers.ModelSerializer):
    product_name = serializers.ReadOnlyField(source='product.name')
    total_price = serializers.ReadOnlyField()

    class Meta:
        model = OrderItem
        fields = ['id', 'product', 'product_name', 'quantity', 'price', 'total_price']


class OrderSerializer(serializers.ModelSerializer):
    items = OrderItemSerializer(many=True, read_only=True)
    total_price = serializers.ReadOnlyField()
    user = serializers.StringRelatedField(read_only=True)

    class Meta:
        model = Order
        fields = [
            'id', 'user', 'status', 'total_price', 'shipping_address',
            'is_paid', 'created_at', 'updated_at', 'items'
        ]

    def create(self, validated_data):
        user = self.context['request'].user
        order = Order.objects.create(user=user, **validated_data)
        return order


class CreateOrderItemSerializer(serializers.ModelSerializer):
    class Meta:
        model = OrderItem
        fields = ['product', 'quantity']

    def validate(self, attrs):
        product = attrs['product']
        if attrs['quantity'] > product.stock:
            raise serializers.ValidationError(f"Not enough stock for {product.name}")
        return attrs

    def create(self, validated_data):
        order = self.context['order']
        product = validated_data['product']
        quantity = validated_data['quantity']
        price = product.price

        # Decrease stock
        product.stock -= quantity
        product.save()

        order_item = OrderItem.objects.create(
            order=order,
            product=product,
            quantity=quantity,
            price=price
        )
        order.calculate_total()
        return order_item
