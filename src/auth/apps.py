from django.apps import AppConfig

from django.utils.translation import gettext_lazy as _


class AuthConfig(AppConfig):
    default_auto_field: str = 'django.db.models.BigAutoField'
    name: str = 'auth'
    label: str = 'default_auth'
    verbose_name: str = _('Users and groups')

    def ready(self):
        import auth.signals