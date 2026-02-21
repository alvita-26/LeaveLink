#!/usr/bin/env python
"""
Admin Setup Script for Student Leave Management System
Run this script to create or update admin credentials
"""

import os
import sys
import django

# Add backend to Python path
sys.path.insert(0, os.path.dirname(__file__))

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'backend.settings')
django.setup()

from student.models import CustomUser


def setup_admin():
    """Interactive admin setup"""
    print("\n" + "="*60)
    print("🔐 ADMIN CREDENTIALS SETUP")
    print("="*60 + "\n")

    # Get admin details
    email = input("Enter admin email (default: admin@gmail.com): ").strip() or "admin@example.com"
    password = input("Enter admin password (default: admin123): ").strip() or "admin123"
    first_name = input("Enter admin first name (default: Admin): ").strip() or "Admin"
    last_name = input("Enter admin last name (default: User): ").strip() or "User"

    print("\n" + "-"*60)
    print("Confirm the following details:")
    print("-"*60)
    print(f"Email:      {email}")
    print(f"Password:   {'*' * len(password)}")
    print(f"First Name: {first_name}")
    print(f"Last Name:  {last_name}")
    print(f"Role:       Admin")
    print("-"*60)

    confirm = input("\nProceed with admin creation? (yes/no): ").strip().lower()

    if confirm != 'yes':
        print("\n❌ Admin creation cancelled.\n")
        return

    # Check if admin already exists
    if CustomUser.objects.filter(email=email).exists():
        print(f"\n⚠️  Admin user with email '{email}' already exists!")
        update = input("Do you want to update the password? (yes/no): ").strip().lower()

        if update == 'yes':
            user = CustomUser.objects.get(email=email)
            user.set_password(password)
            user.save()
            print("\n✅ Password updated successfully!")
        else:
            print("\n❌ No changes made.\n")
        return

    # Create new admin user
    try:
        admin_user = CustomUser.objects.create_superuser(
            username=email,
            email=email,
            password=password,
            first_name=first_name,
            last_name=last_name,
            role='admin'
        )

        print("\n" + "="*60)
        print("✅ ADMIN USER CREATED SUCCESSFULLY!")
        print("="*60)
        print(f"\n📧 Email:    {email}")
        print(f"🔑 Password: {password}")
        print(f"👤 Name:     {first_name} {last_name}")
        print(f"📋 Role:     Admin")
        print("\n" + "-"*60)
        print("🌐 ACCESS POINTS:")
        print("-"*60)
        print(f"Frontend Login:   http://localhost:5174/login")
        print(f"Admin Panel:      http://localhost:8000/admin")
        print(f"API Base:         http://localhost:8000/api/student")
        print("="*60 + "\n")

    except Exception as e:
        print(f"\n❌ Error creating admin user: {str(e)}\n")


if __name__ == '__main__':
    try:
        setup_admin()
    except KeyboardInterrupt:
        print("\n\n❌ Admin setup cancelled by user.\n")
        sys.exit(1)
    except Exception as e:
        print(f"\n❌ Unexpected error: {str(e)}\n")
        sys.exit(1)
