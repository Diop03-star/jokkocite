from django.conf import settings
from rest_framework import status
from rest_framework.decorators import api_view, permission_classes, throttle_classes
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.throttling import AnonRateThrottle
from rest_framework_simplejwt.views import TokenObtainPairView

from .models import User
from .serializers import (
    LoginSerializer,
    RegisterSerializer,
    ResendCodeSerializer,
    UserSerializer,
    VerifyPhoneSerializer,
    tokens_for,
)
from .sms import check_verification_code, send_verification_code


class AuthThrottle(AnonRateThrottle):
    """Limite les tentatives d'inscription/connexion par adresse IP."""

    scope = "auth"


def code_sent_response(phone):
    return {"phone": phone, "demo_mode": settings.DEMO_MODE}


@api_view(["POST"])
@permission_classes([AllowAny])
@throttle_classes([AuthThrottle])
def register(request):
    serializer = RegisterSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)
    user = serializer.save()
    send_verification_code(user.phone)
    return Response(code_sent_response(user.phone), status=status.HTTP_201_CREATED)


@api_view(["POST"])
@permission_classes([AllowAny])
@throttle_classes([AuthThrottle])
def resend_code(request):
    serializer = ResendCodeSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)
    phone = serializer.validated_data["phone"]
    # Même réponse que le numéro existe ou non : on ne révèle pas qui a un compte.
    if User.objects.filter(phone=phone, phone_verified=False).exists():
        send_verification_code(phone)
    return Response(code_sent_response(phone))


@api_view(["POST"])
@permission_classes([AllowAny])
@throttle_classes([AuthThrottle])
def verify_phone(request):
    serializer = VerifyPhoneSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)
    phone = serializer.validated_data["phone"]
    user = User.objects.filter(phone=phone).first()
    if user is None or not check_verification_code(phone, serializer.validated_data["code"]):
        return Response({"code": ["Code incorrect ou expiré."]}, status=status.HTTP_400_BAD_REQUEST)
    user.phone_verified = True
    user.save(update_fields=["phone_verified"])
    return Response(tokens_for(user))


class LoginView(TokenObtainPairView):
    serializer_class = LoginSerializer
    throttle_classes = [AuthThrottle]


@api_view(["GET"])
@permission_classes([IsAuthenticated])
def me(request):
    return Response(UserSerializer(request.user).data)
