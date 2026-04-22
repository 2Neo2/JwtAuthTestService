from rest_framework import serializers
from auth.models import User
from django.core.signing import BadSignature
from django.core.signing import TimestampSigner
from django.utils.translation import gettext_lazy as _
from django.contrib.auth.password_validation import validate_password
import pyotp


signer = TimestampSigner()


# Two Factor.
class PreAuthResponseSerializer(serializers.Serializer):
    detail = serializers.CharField(default='2FA required')
    pre_auth = serializers.CharField()


class TwoFactorResponseSerializer(serializers.Serializer):
    qr = serializers.CharField()
    secret_key = serializers.CharField()


class TwoFactorDataSerializer(serializers.Serializer):
    pre_auth = serializers.CharField(
        required=False,
        write_only=True
    )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        request = self.context.get('request')

        if request and 'pre_auth' not in self.initial_data:
            self.initial_data['pre_auth'] = request.headers.get('X-Pre-Auth')

    def validate_pre_auth(self, value):
        if not value:
            raise serializers.ValidationError(_('Incorrect data.'))

        try:
            user_id = signer.unsign(value, max_age=300)
            return user_id
        except BadSignature:
            raise serializers.ValidationError(_('Incorrect data.'))

    def validate(self, attrs):
        user_id = attrs.get('pre_auth')

        try:
            user = User.objects.get(id=user_id, is_active=True)
            attrs['user'] = user
        except User.DoesNotExist:
            raise serializers.ValidationError(_('User does not exists.'))

        if user.is_qr_created:
            raise serializers.ValidationError(_('Two factor system already created.'))

        return attrs

    def create_two_factor(self) -> User:
        user = self.validated_data['user']
        if not user.two_factor_secret:
            user.two_factor_secret = pyotp.random_base32()
            user.save(update_fields=['two_factor_secret'])

        return user

class VerifyTwoFactorSerializer(serializers.Serializer):
    code = serializers.CharField(max_length=6)
    pre_auth = serializers.CharField(
        required=False,
        write_only=True
    )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        request = self.context.get('request')

        if request and 'pre_auth' not in self.initial_data:
            self.initial_data['pre_auth'] = request.headers.get('X-Pre-Auth')

    def validate_code(self, value):
        if not value.isdigit():
            raise serializers.ValidationError(_('Invalid data.'))
        return value

    def validate(self, attrs):
        code = attrs.get('code')
        pre_auth = attrs.get('pre_auth')

        if not pre_auth:
            raise serializers.ValidationError(_('Invalid data.'))

        try:
            user_id = signer.unsign(pre_auth, max_age=300)
        except BadSignature:
            raise serializers.ValidationError(_('Invalid data.'))

        try:
            user = User.objects.get(id=user_id, is_active=True)
            attrs['user'] = user
        except User.DoesNotExist:
            raise serializers.ValidationError(_('Invalid data.'))

        if not user.verify_two_factor_code(code):
            raise serializers.ValidationError(_('Invalid code.'))

        return attrs


# JwtTokens
class TokenResponseSerializer(serializers.Serializer):
    refresh = serializers.CharField()
    access = serializers.CharField()
    email = serializers.CharField()


class UserRegistrationSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, validators=[validate_password])
    password_repeat = serializers.CharField(write_only=True)

    class Meta:
        model = User
        fields = ('email', 'first_name', 'last_name', 'patronymic', 'password', 'password_repeat')

    def validate(self, data):
        if data['password'] != data['password_repeat']:
            raise serializers.ValidationError(_(''))
        return data

    def create(self, validated_data):
        validated_data.pop('password_repeat')
        user = User.objects.create_user(**validated_data)
        # Назначение роли 'user' (создаётся через миграцию данных)
        # from accounts.models import Role, UserRole
        # user_role = Role.objects.get(name='user')
        # UserRole.objects.create(user=user, role=user_role)
        return user


class LoginSerializer(serializers.Serializer):
    email = serializers.EmailField()
    password = serializers.CharField(write_only=True)

