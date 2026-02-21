#!/usr/bin/env python
"""
Create test data for the Student Leave Management System
Run: python manage.py shell < create_test_data.py
Or: python create_test_data.py
"""

import os
import django

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'backend.settings')
django.setup()

from student.models import CustomUser, Student, LeaveRequest
from datetime import datetime, timedelta

# Clear only previous test leave requests (keep users if present)
print("Clearing existing test leave requests...")
LeaveRequest.objects.all().delete()

# Create or get admin user
print("Creating or fetching admin user...")
admin, created = CustomUser.objects.get_or_create(
    email='admin@example.com',
    defaults={
        'username': 'admin@example.com',
        'first_name': 'Admin',
        'last_name': 'User',
        'role': 'admin',
        'is_staff': True,
    }
)
if created:
    admin.set_password('admin123')
    admin.save()
    print("  Admin created")
else:
    print("  Admin already exists, updating password")
    admin.set_password('admin123')
    admin.is_staff = True
    admin.role = 'admin'
    admin.save()

# Create test students
print("Creating test students...")
students_data = [
    {
        'first_name': 'John',
        'last_name': 'Doe',
        'email': 'john.doe@example.com',
        'register_number': 'BBA001',
        'phone_number': '9876543210',
        'department': 'bba',
        'semester': 4,
        'parent_name': 'Mr. Doe',
        'parent_email': 'parent.doe@example.com',
    },
    {
        'first_name': 'Jane',
        'last_name': 'Smith',
        'email': 'jane.smith@example.com',
        'register_number': 'BCA001',
        'phone_number': '9876543211',
        'department': 'bca',
        'semester': 2,
        'parent_name': 'Mrs. Smith',
        'parent_email': 'parent.smith@example.com',
    },
    {
        'first_name': 'Bob',
        'last_name': 'Johnson',
        'email': 'bob.johnson@example.com',
        'register_number': 'BCOM001',
        'phone_number': '9876543212',
        'department': 'bcom',
        'semester': 6,
        'parent_name': 'Mr. Johnson',
        'parent_email': 'parent.johnson@example.com',
    },
]

students = []
for data in students_data:
    user, ucreated = CustomUser.objects.get_or_create(
        email=data['email'],
        defaults={
            'username': data['email'],
            'first_name': data['first_name'],
            'last_name': data['last_name'],
            'role': 'student',
        }
    )
    if ucreated:
        user.set_password('student123')
        user.save()

    student, screated = Student.objects.get_or_create(
        register_number=data['register_number'],
        defaults={
            'user': user,
            'phone_number': data['phone_number'],
            'department': data['department'],
            'semester': data['semester'],
            'parent_name': data['parent_name'],
            'parent_email': data['parent_email'],
        }
    )
    students.append(student)
    print(f"  Ensured: {user.get_full_name()} ({data['register_number']})")

# Create test leave requests
print("Creating test leave requests...")
leave_requests_data = [
    {
        'student': students[0],
        'leave_type': 'medical',
        'from_date': (datetime.now() + timedelta(days=5)).date(),
        'to_date': (datetime.now() + timedelta(days=7)).date(),
        'reason': 'Dental appointment and follow-up treatment',
        'status': 'pending',
    },
    {
        'student': students[1],
        'leave_type': 'personal',
        'from_date': (datetime.now() + timedelta(days=10)).date(),
        'to_date': (datetime.now() + timedelta(days=12)).date(),
        'reason': 'Family event and travel',
        'status': 'approved',
        'approved_by': admin,
        'remarks': 'Approved by admin',
    },
    {
        'student': students[2],
        'leave_type': 'on_duty',
        'from_date': (datetime.now() + timedelta(days=15)).date(),
        'to_date': (datetime.now() + timedelta(days=16)).date(),
        'reason': 'Seminar and workshop attendance',
        'status': 'pending',
    },
    {
        'student': students[0],
        'leave_type': 'personal',
        'from_date': (datetime.now() + timedelta(days=20)).date(),
        'to_date': (datetime.now() + timedelta(days=22)).date(),
        'reason': 'Vacation planning',
        'status': 'rejected',
        'approved_by': admin,
        'remarks': 'Insufficient notice period',
    },
]

for data in leave_requests_data:
    # Use create to add leaves; if identical exists, skip
    leave = LeaveRequest.objects.create(**data)
    print(f"  Created: Leave for {leave.student.user.first_name} ({leave.status})")

print("\n✓ Test data created successfully!")
print("\nAdmin Login:")
print("  Email: admin@example.com")
print("  Password: admin123")
print("\nStudent Logins:")
for data in students_data:
    print(f"  Email: {data['email']}")
    print(f"  Password: student123")
print("\nBackend: http://localhost:8000")
print("Frontend: http://localhost:5174")
