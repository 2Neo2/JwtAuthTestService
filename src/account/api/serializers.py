from rest_framework import serializers
from auth.models import User
from account.models import Role, BusinessElement, AccessRolesRules
from django.utils.translation import gettext_lazy as _
from django.contrib.auth.password_validation import validate_password


class UserProfileSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ('id', 'email', 'first_name', 'last_name', 'patronymic', 'created_at', 'updated_at')
        read_only_fields = ('id', 'email', 'created_at', 'updated_at')


class LogoutSerializer(serializers.Serializer):
    refresh = serializers.CharField()


class UpdatePasswordSerializer(serializers.Serializer):
    old_password = serializers.CharField(
        required=True,
        write_only=True,
        style={'input_type': 'password'},
        trim_whitespace=False
    )
    new_password = serializers.CharField(
        required=True,
        write_only=True,
        style={'input_type': 'password'},
        trim_whitespace=False,
        min_length=8
    )
    new_password_repeat = serializers.CharField(
        required=True,
        write_only=True,
        style={'input_type': 'password'},
        trim_whitespace=False
    )
    two_factor_code = serializers.CharField(
        required=True,
        write_only=True,
        max_length=6,
        min_length=6
    )

    def validate(self, attrs):
        if attrs['new_password'] != attrs['new_password_repeat']:
            raise serializers.ValidationError(_('Passwords dont match.'))

        user = self.context['request'].user
        if user.check_password(attrs['new_password']):
            raise serializers.ValidationError(_('New password cannot be the same as the old one.'))

        if not user.check_password(attrs['old_password']):
            raise serializers.ValidationError(_('Old password does not match with the current one.'))

        return attrs

    def validate_new_password(self, value):
        user = self.context['request'].user
        try:
            validate_password(value, user)
        except serializers.ValidationError as e:
            error_message = '\n'.join(e.messages)
            raise serializers.ValidationError(error_message)

        return value

    def validate_two_factor_code(self, value):
        user = self.context['request'].user
        if not user.verify_two_factor_code(value):
            raise serializers.ValidationError(_('Invalid two factor code.'))

        return value


class RoleSerializer(serializers.ModelSerializer):
    class Meta:
        model = Role
        fields = ['id', 'name']


class BusinessElementSerializer(serializers.ModelSerializer):
    class Meta:
        model = BusinessElement
        fields = ['id', 'name', 'description']


class AccessRolesRulesSerializer(serializers.ModelSerializer):
    role_name = serializers.CharField(source='role.name', read_only=True)
    element_name = serializers.CharField(source='element.name', read_only=True)

    class Meta:
        model = AccessRolesRules
        fields = [
            'id', 'role', 'role_name', 'element', 'element_name',
            'read_permission', 'read_all_permission',
            'create_permission',
            'update_permission', 'update_all_permission',
            'delete_permission', 'delete_all_permission'
        ]
        read_only_fields = ['id']
