from rest_framework import serializers
from .models import Payment
from apps.orders.models import Order


class PaymentSerializer(serializers.ModelSerializer):
    order_id = serializers.ReadOnlyField(source='order.id')
    user = serializers.StringRelatedField(read_only=True)

    class Meta:
        model = Payment
        fields = [
            'id', 'user', 'order_id', 'amount', 'method', 'status',
            'transaction_id', 'notes', 'created_at', 'updated_at'
        ]
        read_only_fields = ['status', 'transaction_id', 'created_at', 'updated_at']

    def create(self, validated_data):
        user = self.context['request'].user
        order = validated_data.get('order')

        if order.user != user:
            raise serializers.ValidationError("You can only pay for your own orders.")

        if hasattr(order, 'payment'):
            raise serializers.ValidationError("This order already has a payment.")

        payment = Payment.objects.create(user=user, **validated_data)
        order.is_paid = True
        order.status = 'PROCESSING'
        order.save()
        return payment
