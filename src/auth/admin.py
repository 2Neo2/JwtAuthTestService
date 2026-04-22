from django.contrib import admin
from django.contrib.auth.models import Group as BaseGroup
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from django.http import HttpRequest
from django.utils.html import format_html
from django.utils.translation import gettext_lazy as _
from .models import User


admin.site.unregister(BaseGroup)


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    show_facets = admin.ShowFacets.ALWAYS
    # change_form_template: str = 'admin/user/change_form.html'

    list_display: list = ['email', 'first_name', 'last_name', 'is_staff', 'created_at']
    list_filter: list = ['is_active', 'is_staff', 'is_superuser',]
    search_fields: list = ['email']
    ordering = ['email']
    readonly_fields: list = [
        'last_login',
        'created_at',
        'is_2fa_created'
    ]

    fieldsets: tuple = (
        (None, {'fields': ('email', 'first_name', 'last_name', 'patronymic')}),
        (
            _('Permissions'),
            {
                'fields': (
                    'is_active',
                    'is_staff',
                    'is_superuser',
                ),
            },
        ),
        (_('Auth'), {'fields': ('is_2fa_enabled', 'is_2fa_created')}),
        (_('Important dates'), {'fields': ('last_login', 'created_at')}),
    )
    add_fieldsets = (
        (
            None,
            {
                'classes': ('wide',),
                'fields': ('email', 'first_name', 'last_name', 'patronymic', 'password1', 'password2'),
            },
        ),
    )

    def save_model(self, request: HttpRequest, obj: User, *args, **kwargs) -> None:
        if obj.is_superuser:
            obj.is_staff = True
        obj.save()
