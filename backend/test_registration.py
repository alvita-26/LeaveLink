#!/usr/bin/env python
"""
Test script to debug registration and leave application issues
"""
import os
import sys
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'backend.settings')
django.setup()

from student.models import CustomUser, Student
from student.serializers import StudentRegistrationSerializer

# Test 1: Check if Student profiles exist for registered users
print("=" * 60)
print("CHECKING EXISTING USERS AND STUDENT PROFILES")
print("=" * 60)

users = CustomUser.objects.all()
for u in users:
    try:
        s = Student.objects.get(user=u)
        print(f"✓ User: {u.email} -> Student: {s.register_number}")
    except Student.DoesNotExist:
        print(f"✗ User: {u.email} -> NO STUDENT PROFILE")

# Test 2: Try to create a new student via serializer
print("\n" + "=" * 60)
print("TESTING REGISTRATION SERIALIZER")
print("=" * 60)

test_data = {
    'user': {
        'email': 'serializer.test@example.com',
        'first_name': 'Serializer',
        'last_name': 'Test',
    },
    'register_number': 'STEST001',
    'phone_number': '9999999999',
    'department': 'bca',
    'semester': 3,
    'parent_name': 'Parent Test',
    'parent_email': 'parent@test.com',
    'parent_phone': '8888888888',
}

try:
    serializer = StudentRegistrationSerializer(
        data=test_data,
        context={'password': 'testpassword@123'}
    )
    
    if serializer.is_valid():
        print("✓ Serializer validation passed")
        student = serializer.save()
        print(f"✓ Student created: ID={student.id}, Register#={student.register_number}")
        print(f"✓ User created: ID={student.user.id}, Email={student.user.email}")
    else:
        print("✗ Serializer validation failed:")
        print(serializer.errors)
        
except Exception as e:
    print(f"✗ Error: {e}")
    import traceback
    traceback.print_exc()

print("\n" + "=" * 60)
