from rest_framework import generics, status
from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework.permissions import AllowAny
from drf_spectacular.utils import extend_schema, OpenApiExample
from .serializers import (
    PreAuthResponseSerializer,
    TwoFactorDataSerializer,
    TwoFactorResponseSerializer,
    VerifyTwoFactorSerializer,
    TokenResponseSerializer,

    UserRegistrationSerializer,
    LoginSerializer,
)
from auth.models import User
from django.utils.translation import gettext_lazy as _
from django.core.signing import TimestampSigner
from django.contrib.auth.signals import user_logged_in
from django.contrib.auth import authenticate
from utils.exceptions import (
    InvalidCredentialsError,
)

signer = TimestampSigner()


class RegisterView(generics.CreateAPIView):
    queryset = User.objects.all()
    serializer_class = UserRegistrationSerializer
    permission_classes = [AllowAny]


class LoginView(generics.GenericAPIView):
    permission_classes = [AllowAny]
    serializer_class = LoginSerializer

    def post(self, request) -> Response:
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        email = serializer.validated_data['email']
        password = serializer.validated_data['password']

        user = authenticate(request, username=email, password=password)
        if not user or not user.is_active:
            raise InvalidCredentialsError()
        
        if user.is_2fa_enabled:
            pre_auth_token = signer.sign(str(user.id))
            return Response(
                PreAuthResponseSerializer({"pre_auth": pre_auth_token}).data,
                status=status.HTTP_200_OK
            )
        
        access_token, refresh_token = user.create_jwt_tokens()
        token_data = {
            'refresh': refresh_token,
            'access': access_token,
            'email': user.email
        }
        return Response(
            TokenResponseSerializer(token_data).data,
            status=status.HTTP_200_OK
        )
    

class ConfirmTwoFactorAuthUserView(generics.GenericAPIView):
    permission_classes = [AllowAny]

    def get_serializer_class(self):
        if self.request.method == 'GET':
            return TwoFactorDataSerializer

        return VerifyTwoFactorSerializer
    
    def get_serializer_context(self):
        context = super().get_serializer_context()
        context.update({'request': self.request})
        return context
    
    def get(self, request: Request) -> Response:
        serializer = self.get_serializer(data={})
        serializer.is_valid(raise_exception=True)

        user = serializer.create_two_factor()
        two_factor_response_data = {
            'qr': user.get_qr(),
            'secret_key': user.two_factor_secret
        }

        return Response(
            TwoFactorResponseSerializer(two_factor_response_data).data,
            status=status.HTTP_200_OK
        )
    
    def post(self, request: Request) -> Response:
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        user = serializer.validated_data['user']
        if not user.is_qr_created:
            user.is_qr_created = True
            user.save(update_fields=["is_qr_created"])

        access_token, refresh_token = user.create_jwt_tokens()
        
        user_logged_in.send(
            sender=user.__class__,
            request=request,
            user=user
        )

        token_data = {
            'refresh': refresh_token,
            'access': access_token,
            'email': user.email
        }

        return Response(
            TokenResponseSerializer(token_data).data,
            status=status.HTTP_200_OK
        )
