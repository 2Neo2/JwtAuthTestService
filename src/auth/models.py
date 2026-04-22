import uuid
from datetime import datetime
from typing import Optional
import pyotp
import qrcode
import base64
from io import BytesIO
from django.db import models
from django.contrib.auth.models import (
    AbstractBaseUser,
    PermissionsMixin,
    BaseUserManager
)
from django.contrib.auth.models import Group as BaseGroup
from rest_framework_simplejwt.tokens import RefreshToken
from django.utils.translation import gettext_lazy as _
from django.utils.translation import pgettext_lazy
from account.models import Role


class UserManager(BaseUserManager):
    use_in_migrations: bool = True

    def _create_user(
        self,
        email: str,
        password: str,
        first_name: str,
        last_name: str,
        is_staff: bool = False,
        is_superuser: bool = False
    ) -> 'User':
        user = self.model(
            email=email,
            first_name=first_name,
            last_name=last_name,
            is_staff=is_staff,
            is_superuser=is_superuser
        )
        user.set_password(password)
        user.save()
        return user

    def create_user(
        self,
        email: str,
        password: str,
        first_name: str,
        last_name: str,
        is_staff: bool = False
    ) -> 'User':
        return self._create_user(
            email, password, first_name, last_name,
            is_staff=is_staff
        )

    def create_superuser(
        self,
        email: str,
        password: str,
        first_name: str,
        last_name: str
    ) -> 'User':
        return self._create_user(
            email, password, first_name, last_name,
            is_staff=True, is_superuser=True
        )

    def change_password(self, user: 'User', new_password: str) -> 'User':
        user.set_password(new_password)
        user.save(update_fields=['password'])
        return user


class User(AbstractBaseUser, PermissionsMixin):
    id: uuid.UUID = models.UUIDField(unique=True, primary_key=True, editable=False)

    email: str = models.CharField(
        unique=True,
        db_index=True,
        max_length=50,
        verbose_name=_('Email')
    )
    first_name: str = models.CharField(
        max_length=70,
        verbose_name=_('First Name')
    )
    last_name: str = models.CharField(
        max_length=70,
        verbose_name=_('Last Name')
    )
    patronymic: str = models.CharField(
        max_length=150,
        blank=True,
        null=True,
        verbose_name=_('Patronymic')
    )
    created_at: datetime = models.DateTimeField(
        auto_now_add=True,
        verbose_name=_('Created date')
    )
    updated_at: datetime = models.DateTimeField(
        auto_now_add=True,
        verbose_name=_('Updated date')
    )
    role = models.ForeignKey(
        Role,
        on_delete=models.SET_NULL,
        null=True,
        blank=True
    )

    is_active: bool = models.BooleanField(
        default=True,
        verbose_name=_('Is active')
    )
    is_staff: bool = models.BooleanField(
        default=False,
        verbose_name=_('Is staff')
    )
    is_superuser: bool = models.BooleanField(
        default=False,
        verbose_name=_('Is superuser')
    )

    two_factor_secret: str = models.CharField(
        blank=True,
        null=True,
        max_length=32
    )
    is_2fa_enabled: bool = models.BooleanField(default=False)
    is_2fa_created: bool = models.BooleanField(default=False)

    objects: models.Manager = UserManager()

    USERNAME_FIELD: str = 'email'
    REQUIRED_FIELDS: list = ['first_name', 'last_name']

    class Meta:
        verbose_name = _('User')
        verbose_name_plural = pgettext_lazy('admin label', 'Users')
        ordering = ['-created_at']

    def __str__(self) -> str:
        return self.email

    def save(self, *args, **kwargs) -> None:
        if self.pk is None:
            self.pk = uuid.uuid4()
        super().save(*args, **kwargs)

    def get_provisioning_uri(self) -> str:
        totp = pyotp.TOTP(self.two_factor_secret)
        return totp.provisioning_uri(
            name=self.email,
            issuer_name='2FA AythJwtService'
        )

    def get_qr(self) -> str | None:
        if not self.two_factor_secret:
            return None

        uri = self.get_provisioning_uri()
        qr = qrcode.make(uri)
        buffer = BytesIO()
        qr.save(buffer, format='PNG')

        return base64.b64encode(buffer.getvalue()).decode()

    def verify_two_factor_code(self, code: str) -> bool:
        if not self.two_factor_secret:
            return False

        totp = pyotp.TOTP(self.two_factor_secret)
        return totp.verify(code)
    
    def create_jwt_tokens(self) -> tuple[str, str]:
        refresh = RefreshToken.for_user(self)
        return str(refresh.access_token), str(refresh)


class UserSession(models.Model):
    user: User = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='sessions'
    )
    session_key: str = models.CharField(
        max_length=40,
        unique=True
    )
    user_agent: str = models.CharField(max_length=200)
    device: str = models.CharField(max_length=200)
    ip_address: Optional[str] = models.GenericIPAddressField(
        null=True,
        blank=True
    )
    created_at: datetime = models.DateTimeField(
        auto_now_add=True
    )
