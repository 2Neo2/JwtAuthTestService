from django.apps import AppConfig

from django.utils.translation import gettext_lazy as _


class AccountConfig(AppConfig):
    default_auto_field: str = 'django.db.models.BigAutoField'
    name: str = 'account'
    verbose_name: str = _('Account')
