from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from student.models import CustomUser

User = get_user_model()


class Command(BaseCommand):
    help = 'Create a superuser with admin role'

    def add_arguments(self, parser):
        parser.add_argument(
            '--email',
            type=str,
            default='admin@example.com',
            help='Admin email address'
        )
        parser.add_argument(
            '--password',
            type=str,
            default='admin123',
            help='Admin password'
        )
        parser.add_argument(
            '--first-name',
            type=str,
            default='Admin',
            help='Admin first name'
        )
        parser.add_argument(
            '--last-name',
            type=str,
            default='User',
            help='Admin last name'
        )

    def handle(self, *args, **options):
        email = options['email']
        password = options['password']
        first_name = options['first_name']
        last_name = options['last_name']

        # Check if admin already exists
        if CustomUser.objects.filter(email=email).exists():
            self.stdout.write(
                self.style.WARNING(
                    f'Admin user with email "{email}" already exists!'
                )
            )
            return

        # Create admin user
        admin_user = CustomUser.objects.create_superuser(
            username=email,
            email=email,
            password=password,
            first_name=first_name,
            last_name=last_name,
            role='admin'
        )

        self.stdout.write(
            self.style.SUCCESS(
                f'✅ Admin user created successfully!\n'
                f'Email: {email}\n'
                f'Password: {password}\n'
                f'Role: Admin\n'
                f'\nYou can now login at:\n'
                f'- Frontend: http://localhost:5174/login\n'
                f'- Backend Admin: http://localhost:8000/admin'
            )
        )
