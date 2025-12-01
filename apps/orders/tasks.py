from celery import shared_task
from asgiref.sync import async_to_sync
from channels.layers import get_channel_layer
from apps.orders.models import Order

@shared_task
def notify_order_status(order_id, message):
    try:
        order = Order.objects.get(id=order_id)
        channel_layer = get_channel_layer()
        async_to_sync(channel_layer.group_send)(
            f"user_{order.user.id}",
            {
                "type": "send_notification",
                "message": message,
            }
        )
    except Order.DoesNotExist:
        print(f"Order {order_id} does not exist")
