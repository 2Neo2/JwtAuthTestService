from django.urls import path
from .views import (
    RegisterView,
    LoginView,
    ConfirmTwoFactorAuthUserView,
)
from rest_framework_simplejwt.views import TokenRefreshView


urlpatterns: list = [
    path('register/', RegisterView.as_view(), name='user_register'),
    path('login/', LoginView.as_view(), name='user_login'),
    path('token/refresh/', TokenRefreshView.as_view(), name='user_token_refresh'),
    path('confirm-2fa/', ConfirmTwoFactorAuthUserView.as_view(), name='user_2fa_confirm_auth')
]