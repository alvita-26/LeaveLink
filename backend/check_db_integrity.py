#!/usr/bin/env python
"""
Clean database and verify all test users have Student profiles
"""
import os
import sys
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'backend.settings')
django.setup()

from student.models import CustomUser, Student, LeaveRequest
from rest_framework.authtoken.models import Token

print("=" * 70)
print("DATABASE INTEGRITY CHECK")
print("=" * 70)

print("\n1. CHECKING ALL USERS AND THEIR PROFILES")
print("-" * 70)

users = CustomUser.objects.all()
print(f"Total users: {users.count()}\n")

students_without_profile = []
for u in users:
    try:
        s = Student.objects.get(user=u)
        token = Token.objects.filter(user=u).exists()
        print(f"✓ {u.email:40} → Student: {s.register_number:15} Token: {token}")
    except Student.DoesNotExist:
        print(f"✗ {u.email:40} → NO STUDENT PROFILE")
        students_without_profile.append(u)

print(f"\n2. USERS WITHOUT STUDENT PROFILES: {len(students_without_profile)}")
print("-" * 70)

if students_without_profile:
    print("These users will fail when trying to apply for leave:")
    for u in students_without_profile:
        print(f"  - {u.email} (ID: {u.id})")
    
    response = input("\nDelete these users? (y/n): ").strip().lower()
    if response == 'y':
        for u in students_without_profile:
            print(f"  Deleting {u.email}...")
            u.delete()
        print(f"✓ Deleted {len(students_without_profile)} users")
else:
    print("✓ All users have Student profiles!")

print(f"\n3. STATISTICS")
print("-" * 70)

total_leaves = LeaveRequest.objects.count()
pending_leaves = LeaveRequest.objects.filter(status='pending').count()
approved_leaves = LeaveRequest.objects.filter(status='approved').count()
rejected_leaves = LeaveRequest.objects.filter(status='rejected').count()

print(f"Total leave requests: {total_leaves}")
print(f"  - Pending: {pending_leaves}")
print(f"  - Approved: {approved_leaves}")
print(f"  - Rejected: {rejected_leaves}")

print(f"\n4. VERIFYING API CONNECTIVITY")
print("-" * 70)

try:
    import requests
    response = requests.get("http://localhost:8000/api/student/login/", timeout=3)
    print(f"✓ Backend API responding on http://localhost:8000")
except:
    print(f"✗ Backend API not responding - make sure server is running")

print("\n" + "=" * 70)
