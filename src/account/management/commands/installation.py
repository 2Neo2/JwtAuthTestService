from django.core.management.base import BaseCommand
from account.models import Role, BusinessElement, AccessRolesRules
from auth.models import User

class Command(BaseCommand):
    help = 'Инициализация ролей, элементов и правил доступа'

    def handle(self, *args, **options):
        elements = {}
        for code, name in [
            ('users', 'Пользователи'),
            ('products', 'Товары'),
            ('orders', 'Заказы'),
            ('access_rules', 'Правила доступа'),
        ]:
            el, _ = BusinessElement.objects.get_or_create(
                name=code,
                defaults={'description': name}
            )
            elements[code] = el

        role_names = ['admin', 'manager', 'user', 'guest']
        roles = {}
        for rname in role_names:
            role, _ = Role.objects.get_or_create(name=rname)
            roles[rname] = role

        AccessRolesRules.objects.all().delete()

        users_data = [
            ('admin@example.com', 'Admin', 'Adminov', 'adminpass', 'admin'),
            ('admin2@example.com', 'Admin2', 'Adminov2', 'adminpass2', 'admin'),
            ('manager@example.com', 'Manager', 'Managerov', 'managerpass', 'manager'),
            ('manager2@example.com', 'Manager2', 'Managerov2', 'managerpass2', 'manager'),
            ('user@example.com', 'User', 'Userov', 'userpass', 'user'),
            ('user2@example.com', 'User2', 'Userov2', 'userpass2', 'user'),
            ('guest@example.com', 'Guest', 'Guestov', 'guestpass', 'guest'),
            ('guest2@example.com', 'Guest2', 'Guestov2', 'guestpass2', 'guest'),
        ]

        for email, first_name, last_name, pwd, role_name in users_data:
            user, created = User.objects.get_or_create(
                email=email,
                defaults={
                    'first_name': first_name,
                    'last_name': last_name,
                }
            )
            if created:
                user.set_password(pwd)
                user.save()

            user.role = roles[role_name]
            user.save()

        for el in elements.values():
            AccessRolesRules.objects.get_or_create(
                role=roles['admin'],
                element=el,
                defaults={
                    'read_permission': True,
                    'read_all_permission': True,
                    'create_permission': True,
                    'update_permission': True,
                    'update_all_permission': True,
                    'delete_permission': True,
                    'delete_all_permission': True,
                }
            )

        for code in ['products', 'orders']:
            AccessRolesRules.objects.get_or_create(
                role=roles['manager'],
                element=elements[code],
                defaults={
                    'read_permission': True,
                    'read_all_permission': True,
                    'create_permission': True,
                    'update_permission': True,
                    'update_all_permission': True,
                    'delete_permission': True,
                    'delete_all_permission': False,
                }
            )

        AccessRolesRules.objects.get_or_create(
            role=roles['user'],
            element=elements['products'],
            defaults={
                'read_permission': True,
                'read_all_permission': False,
                'create_permission': True,
                'update_permission': True,
                'update_all_permission': False,
                'delete_permission': True,
                'delete_all_permission': False,
            }
        )
        AccessRolesRules.objects.get_or_create(
            role=roles['user'],
            element=elements['orders'],
            defaults={
                'read_permission': True,
                'read_all_permission': False,
                'create_permission': True,
                'update_permission': True,
                'update_all_permission': False,
                'delete_permission': False,
                'delete_all_permission': False,
            }
        )

        AccessRolesRules.objects.get_or_create(
            role=roles['guest'],
            element=elements['products'],
            defaults={
                'read_permission': False,
                'read_all_permission': True,
                'create_permission': False,
                'update_permission': False,
                'update_all_permission': False,
                'delete_permission': False,
                'delete_all_permission': False,
            }
        )