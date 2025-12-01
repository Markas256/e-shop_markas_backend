from rest_framework import viewsets, status
from rest_framework.decorators import action, api_view, permission_classes
from rest_framework.permissions import IsAdminUser, AllowAny
from rest_framework.response import Response
from .models import Product, Order, AdminNotification, Payment
from .serializers import ProductSerializer, OrderSerializer, AdminNotificationSerializer, PaymentSerializer
from django.shortcuts import get_object_or_404
from .services.payment_providers import initiate_payment, validate_webhook
from rest_framework import generics, permissions
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.views import TokenObtainPairView
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer
from django.contrib.auth import get_user_model
from .serializers import RegisterSerializer, UserSerializer

User = get_user_model()


# 🔹 Custom JWT Login
class CustomTokenObtainPairSerializer(TokenObtainPairSerializer):
    @classmethod
    def get_token(cls, user):
        token = super().get_token(user)
        token["role"] = user.role
        token["username"] = user.username
        return token


class LoginView(TokenObtainPairView):
    serializer_class = CustomTokenObtainPairSerializer


# 🔹 Register User
class RegisterView(generics.CreateAPIView):
    queryset = User.objects.all()
    serializer_class = RegisterSerializer
    permission_classes = [permissions.AllowAny]


# 🔹 Get or Update Profile
class ProfileView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        serializer = UserSerializer(request.user)
        return Response(serializer.data)

    def put(self, request):
        serializer = UserSerializer(request.user, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=400)

class ProductViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Product.objects.all().order_by('name')
    serializer_class = ProductSerializer
    permission_classes = [AllowAny]


class OrderViewSet(viewsets.ModelViewSet):
    queryset = Order.objects.all().order_by('-created_at')
    serializer_class = OrderSerializer

    def get_permissions(self):
        if self.action in ['create']:
            return [AllowAny()]
        return [IsAdminUser()]

    @action(detail=True, methods=['post'], permission_classes=[IsAdminUser])
    def verify(self, request, pk=None):
        order = get_object_or_404(Order, pk=pk)
        if order.status != 'pending_verification':
            return Response({'detail': 'Order is not pending verification'}, status=status.HTTP_400_BAD_REQUEST)
        order.status = 'verified'
        order.save()
        return Response({'detail': 'Order verified'})


@api_view(['POST'])
@permission_classes([AllowAny])
def payment_initiate(request):
    """
    Expects: order_id, provider, phone
    Initiates provider payment and creates Payment row.
    """
    order_id = request.data.get('order_id')
    provider = request.data.get('provider')
    phone = request.data.get('phone')
    order = get_object_or_404(Order, pk=order_id)

    payment = Payment.objects.create(order=order, provider=provider, amount=order.total_amount)
    callback_url = request.build_absolute_uri('/api/webhooks/payment/')
    try:
        provider_resp = initiate_payment(provider, phone, float(order.total_amount), order.id, callback_url)
        payment.provider_reference = provider_resp.get('reference') if isinstance(provider_resp, dict) else None
        payment.save()
        return Response({'detail': 'initiated', 'provider_response': provider_resp})
    except Exception as e:
        payment.status = 'failed'
        payment.save()
        return Response({'detail': str(e)}, status=status.HTTP_400_BAD_REQUEST)


@api_view(['POST'])
@permission_classes([AllowAny])
def payment_webhook(request):
    """
    Provider will POST here on payment result.
    Payload must include provider, provider_reference, status.
    """
    provider = request.data.get('provider')
    if not validate_webhook(provider, request):
        return Response(status=status.HTTP_400_BAD_REQUEST)

    provider_ref = request.data.get('provider_reference')
    status_str = request.data.get('status')  # 'success' or 'failed'
    try:
        payment = Payment.objects.get(provider_reference=provider_ref)
    except Payment.DoesNotExist:
        return Response({'detail': 'payment not found'}, status=status.HTTP_404_NOT_FOUND)

    if status_str == 'success':
        payment.status = 'success'
        payment.save()
        order = payment.order
        order.status = 'paid'
        order.save()
        AdminNotification.objects.create(order=order, order_type=order.order_type, message=f"Order #{order.id} paid via {payment.provider}")
        return Response({'detail': 'ok'})
    else:
        payment.status = 'failed'
        payment.save()
        return Response({'detail': 'payment failed'})


class AdminNotificationViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = AdminNotification.objects.all().order_by('-created_at')
    serializer_class = AdminNotificationSerializer
    permission_classes = [IsAdminUser]
