from celery import shared_task
from asgiref.sync import async_to_sync
from channels.layers import get_channel_layer

@shared_task
def send_notification(user_id, message):
    channel_layer = get_channel_layer()
    async_to_sync(channel_layer.group_send)(
        f"user_{user_id}",
        {
            "type": "send_notification",
            "content": {"message": message},
        }
    )

@shared_task
def send_welcome_email(user_email):
    # Example: integrate with Django Email or any third-party service
    from django.core.mail import send_mail
    send_mail(
        subject="Welcome to E-Shop!",
        message="Thanks for registering!",
        from_email="no-reply@eshop.com",
        recipient_list=[user_email],
    )
