from django.contrib import admin
from django.utils.translation import gettext_lazy as _
from .models import Role, BusinessElement, AccessRolesRules

@admin.register(Role)
class RoleAdmin(admin.ModelAdmin):
    list_display = ['id', 'name']
    search_fields = ['name']
    ordering = ['name']


@admin.register(BusinessElement)
class BusinessElementAdmin(admin.ModelAdmin):
    list_display = ['id', 'name', 'description']
    search_fields = ['name']
    list_filter = ['name']
    ordering = ['name']


@admin.register(AccessRolesRules)
class AccessRolesRulesAdmin(admin.ModelAdmin):
    list_display = [
        'id', 'role', 'element',
        'read_permission', 'read_all_permission',
        'create_permission',
        'update_permission', 'update_all_permission',
        'delete_permission', 'delete_all_permission'
    ]
    list_filter = ['role', 'element', 'read_permission', 'create_permission']
    search_fields = ['role__name', 'element__name']
    list_editable = [
        'read_permission', 'read_all_permission',
        'create_permission',
        'update_permission', 'update_all_permission',
        'delete_permission', 'delete_all_permission'
    ]
    raw_id_fields = ['role', 'element']
    ordering = ['role__name', 'element__name']