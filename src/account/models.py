from django.db import models
from django.utils.translation import gettext_lazy as _


class Role(models.Model):
    name: str = models.CharField(
        max_length=50,
        unique=True
    )

    class Meta:
        verbose_name = _('Role')
        verbose_name_plural = _('Roles')
    
    def __str__(self):
        return self.name


class BusinessElement(models.Model):
    name: str = models.CharField(
        max_length=50,
        unique=True
    )
    description: str = models.TextField(blank=True)

    class Meta:
        verbose_name = _('Buisness Element')
        verbose_name_plural = _('Buisness Elements')
    
    def __str__(self):
        return self.name


class AccessRolesRules(models.Model):
    role: Role = models.ForeignKey(
        Role,
        on_delete=models.CASCADE
    )
    element: BusinessElement= models.ForeignKey(
        BusinessElement,
        on_delete=models.CASCADE
    )
    
    read_permission: bool = models.BooleanField(default=False)
    read_all_permission: bool = models.BooleanField(default=False)
    create_permission: bool = models.BooleanField(default=False)
    update_permission: bool = models.BooleanField(default=False)
    update_all_permission: bool = models.BooleanField(default=False)
    delete_permission: bool = models.BooleanField(default=False)
    delete_all_permission: bool = models.BooleanField(default=False)
    
    class Meta:
        verbose_name = _('Access Roles Rule')
        verbose_name_plural = _('Access Roles Rule')
        unique_together = ('role', 'element')
    
    def __str__(self):
        return f"{self.role.name} -> {self.element.name}"
