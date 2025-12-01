from celery import shared_task
from .models import AdminNotification

@shared_task
def send_admin_notifications():
    notifs = AdminNotification.objects.filter(delivered=False)
    for n in notifs:
        # call SMS gateway or push notification here (stub)
        # e.g. sms_send_to_admins(n.message)
        n.delivered = True
        n.save()
