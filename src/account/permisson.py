from rest_framework.permissions import BasePermission
from rest_framework.exceptions import PermissionDenied
from account.models import AccessRolesRules, BusinessElement

class HasResourcePermission(BasePermission):
    def __init__(self, element_code, action):
        self.element_code = element_code
        self.action = action

    def has_permission(self, request, view):
        user = request.user
        if not user or not user.is_authenticated:
            return False

        try:
            element = BusinessElement.objects.get(code=self.element_code)
            rule = AccessRolesRules.objects.get(role=user.role, element=element)
        except (BusinessElement.DoesNotExist, AccessRolesRules.DoesNotExist):
            raise PermissionDenied("Нет прав для этого ресурса")

        if self.action == 'create':
            return rule.create_permission

        if self.action == 'list':
            return rule.read_all_permission

        return True

    def has_object_permission(self, request, view, obj):
        user = request.user
        try:
            element = BusinessElement.objects.get(code=self.element_code)
            rule = AccessRolesRules.objects.get(role=user.role, element=element)
        except (BusinessElement.DoesNotExist, AccessRolesRules.DoesNotExist):
            return False

        is_owner = (getattr(obj, 'owner_id', None) == user.id or
                    getattr(obj, 'owner', None) == user)

        if self.action == 'read':
            if is_owner:
                return rule.read_permission
            else:
                return rule.read_all_permission
        elif self.action == 'update':
            if is_owner:
                return rule.update_permission
            else:
                return rule.update_all_permission
        elif self.action == 'delete':
            if is_owner:
                return rule.delete_permission
            else:
                return rule.delete_all_permission
        return False

        
