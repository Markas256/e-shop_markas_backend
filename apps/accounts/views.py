from rest_framework import generics, permissions
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.views import TokenObtainPairView
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer
from django.contrib.auth import get_user_model
from .serializers import RegisterSerializer, UserSerializer
from .tasks import send_welcome_email, send_notification 
from django.contrib.sites.shortcuts import get_current_site
from django.urls import reverse
from django.utils.http import urlsafe_base64_encode, urlsafe_base64_decode
from django.utils.encoding import force_bytes, force_str
from django.shortcuts import redirect
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from .models import User
from .tokens import email_verification_token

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

def perform_create(self, serializer):
    user = serializer.save()
    send_welcome_email.delay(user.email)
    send_notification.delay(user.id, "welcome to E-shop!")
    return user

class VerifyEmail(APIView):
    def get(self, request, uidb64, token):
        try:
            uid = force_str(urlsafe_base64_decode(uidb64))
            user = User.objects.get(pk=uid)
        except (TypeError, ValueError, OverflowError, User.DoesNotExist):
            user = None

        if user is not None and email_verification_token.check_token(user, token):
            user.is_verified = True
            user.save()
            return Response({"message": "Email verified successfully"}, status=status.HTTP_200_OK)
        return Response({"error": "Invalid verification link"}, status=status.HTTP_400_BAD_REQUEST)
    
def perform_create(self, serializer):
    user = serializer.save()
    send_welcome_email.delay(user.email)
    send_notification.delay(user.id, "Welcome to E-Shop!")

    # Send verification email
    current_site = get_current_site(self.request)
    uid = urlsafe_base64_encode(force_bytes(user.pk))
    token = email_verification_token.make_token(user)
    link = f"http://{current_site.domain}/api/accounts/verify-email/{uid}/{token}/"

    email = EmailMessage(
        subject="Verify your E-Shop account",
        body=f"Click the link to verify your email: {link}",
        to=[user.email],
    )
    email.send(fail_silently=False)

    return user

def perform_update(self, serializer):
    user = serializer.save()
    send_notification.delay(user.id, "your profile was updated successfully")
    return user 