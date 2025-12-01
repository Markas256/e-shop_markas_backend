from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import ProductViewSet, OrderViewSet, payment_initiate, payment_webhook, AdminNotificationViewSet

router = DefaultRouter()
router.register(r'products', ProductViewSet, basename='product')
router.register(r'orders', OrderViewSet, basename='order')
router.register(r'admin/notifications', AdminNotificationViewSet, basename='admin-notifications')

urlpatterns = [
    path('', include(router.urls)),
    path('payments/initiate/', payment_initiate, name='payment-initiate'),
    path('webhooks/payment/', payment_webhook, name='payment-webhook'),
]
