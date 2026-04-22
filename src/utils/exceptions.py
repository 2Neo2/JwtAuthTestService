from rest_framework.exceptions import APIException
from rest_framework import status
from django.utils.translation import gettext_lazy as _


class BusinessError(APIException):
    status_code = status.HTTP_400_BAD_REQUEST


class InvalidCredentialsError(BusinessError):
    status_code = status.HTTP_401_UNAUTHORIZED
    error = _('Invalid credentials.')


class Invalid2FaCodeError(BusinessError):
    error = _('Invalid code.')


class InvalidRefreshTokenError(BusinessError):
    error = _('Invalid refresh token.')
