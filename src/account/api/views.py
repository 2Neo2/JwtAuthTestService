from rest_framework import generics, status, permissions
from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework_simplejwt.exceptions import TokenError
from drf_spectacular.utils import extend_schema, OpenApiExample
from .serializers import (
    UserProfileSerializer,
    LogoutSerializer,
    UpdatePasswordSerializer,
    AccessRolesRulesSerializer
)
from account.models import AccessRolesRules
from auth.api.serializers import TokenResponseSerializer
from django.utils.translation import gettext_lazy as _
from django.contrib.auth.signals import user_logged_out
from utils.exceptions import (
    InvalidRefreshTokenError
)
from auth.models import User


class ProfileView(generics.RetrieveUpdateAPIView):
    serializer_class = UserProfileSerializer
    permission_classes = [IsAuthenticated]

    def get_object(self):
        return self.request.user
    

class LogoutView(generics.GenericAPIView):
    serializer_class = LogoutSerializer
    permission_classes = [IsAuthenticated]

    def post(self, request):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        try:
            refresh_token = RefreshToken(serializer.validated_data['refresh'])
            refresh_token.blacklist()

            user_logged_out.send(
                sender=request.user.__class__,
                request=request,
                user=request.user
            )

            response = Response(status=status.HTTP_204_NO_CONTENT)
            response.delete_cookie('access_token')
            response.delete_cookie('refresh_token')

        except TokenError:
            raise InvalidRefreshTokenError()

        return Response(status=status.HTTP_204_NO_CONTENT)


class DeleteAccountView(generics.GenericAPIView):
    serializer_class = LogoutSerializer
    permission_classes = [IsAuthenticated]

    def post(self, request):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        user = request.user
        user.is_active = False
        user.save()

        try:
            refresh_token = RefreshToken(serializer.validated_data['refresh'])
            refresh_token.blacklist()

            response = Response(status=status.HTTP_204_NO_CONTENT)
            response.delete_cookie('access_token')
            response.delete_cookie('refresh_token')
    
        except TokenError:
            raise InvalidRefreshTokenError()
        
        return response
    

class UpdatePasswordView(generics.GenericAPIView):
    permission_classes = [IsAuthenticated]
    serializer_class = UpdatePasswordSerializer

    def get_serializer_context(self):
        context = super().get_serializer_context()
        context.update({'request': self.request})
        return context

    def post(self, request: Request) -> Response:
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        user = request.user
        new_password = serializer.validated_data['new_password']
        User.objects.change_password(user, new_password)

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


class IsAdminUser(permissions.BasePermission):
    def has_permission(self, request, view):
        return request.user and request.user.is_authenticated and request.user.is_staff


class AdminPermissionListCreate(generics.ListCreateAPIView):
    queryset = AccessRolesRules.objects.select_related('role', 'element').all()
    serializer_class = AccessRolesRulesSerializer
    permission_classes = [IsAdminUser]


class AdminPermissionDetail(generics.RetrieveUpdateDestroyAPIView):
    queryset = AccessRolesRules.objects.select_related('role', 'element').all()
    serializer_class = AccessRolesRulesSerializer
    permission_classes = [IsAdminUser]
