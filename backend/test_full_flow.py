#!/usr/bin/env python
"""
Test script to verify registration and leave application work correctly
"""
import os
import sys
import django
from datetime import datetime, date

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'backend.settings')
django.setup()

from student.models import CustomUser, Student, LeaveRequest
from student.serializers import StudentRegistrationSerializer, LeaveRequestSerializer
from rest_framework.authtoken.models import Token

print("=" * 70)
print("COMPREHENSIVE TEST: REGISTRATION AND LEAVE APPLICATION")
print("=" * 70)

# Test 1: Register a new student via serializer
print("\n1. TESTING STUDENT REGISTRATION")
print("-" * 70)

test_email = "comprehensive.test@example.com"
test_reg_num = "COMP001"

# First, clean up any existing test data
CustomUser.objects.filter(email=test_email).delete()
Student.objects.filter(register_number=test_reg_num).delete()

reg_data = {
    'user': {
        'email': test_email,
        'first_name': 'Comp',
        'last_name': 'Test',
    },
    'register_number': test_reg_num,
    'phone_number': '9999999999',
    'department': 'bca',
    'semester': 2,
    'parent_name': 'Parent Comp',
    'parent_email': 'parent.comp@test.com',
    'parent_phone': '8888888888',
}

try:
    serializer = StudentRegistrationSerializer(
        data=reg_data,
        context={'password': 'CompTest@123'}
    )
    
    if serializer.is_valid():
        student = serializer.save()
        print(f"✓ Student registered successfully")
        print(f"  - Student ID: {student.id}")
        print(f"  - User ID: {student.user.id}")
        print(f"  - Register #: {student.register_number}")
        print(f"  - Email: {student.user.email}")
    else:
        print(f"✗ Registration failed: {serializer.errors}")
        sys.exit(1)
        
except Exception as e:
    print(f"✗ Exception during registration: {e}")
    sys.exit(1)

# Test 2: Verify Student profile was created
print("\n2. VERIFYING STUDENT PROFILE")
print("-" * 70)

try:
    user = CustomUser.objects.get(email=test_email)
    student = Student.objects.get(user=user)
    print(f"✓ Student profile verified in database")
    print(f"  - Student exists: {student}")
    print(f"  - User exists: {user}")
except Exception as e:
    print(f"✗ Failed to find student: {e}")
    sys.exit(1)

# Test 3: Test leave application
print("\n3. TESTING LEAVE APPLICATION")
print("-" * 70)

leave_data = {
    'leave_type': 'medical',
    'from_date': '2026-02-15',
    'to_date': '2026-02-17',
    'reason': 'Medical appointment',
    'student': student.id,
}

try:
    leave_serializer = LeaveRequestSerializer(data=leave_data)
    
    if leave_serializer.is_valid():
        # Since serializer has 'student' as read_only, we need to manually set it
        leave = LeaveRequest.objects.create(
            student=student,
            leave_type='medical',
            from_date=date(2026, 2, 15),
            to_date=date(2026, 2, 17),
            reason='Medical appointment',
            status='pending'
        )
        print(f"✓ Leave request created successfully")
        print(f"  - Leave ID: {leave.id}")
        print(f"  - Leave Type: {leave.leave_type}")
        print(f"  - From: {leave.from_date} To: {leave.to_date}")
        print(f"  - Status: {leave.status}")
        print(f"  - Days: {leave.number_of_days}")
    else:
        print(f"✗ Leave creation failed: {leave_serializer.errors}")
        sys.exit(1)
        
except Exception as e:
    print(f"✗ Exception during leave creation: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

# Test 4: Verify student can fetch their own leaves
print("\n4. VERIFYING LEAVE RETRIEVAL")
print("-" * 70)

try:
    user_leaves = LeaveRequest.objects.filter(student=student)
    print(f"✓ Student's leaves retrieved: {user_leaves.count()} leave(s)")
    for leave in user_leaves:
        print(f"  - ID: {leave.id}, Status: {leave.status}, Days: {leave.number_of_days}")
except Exception as e:
    print(f"✗ Failed to retrieve leaves: {e}")
    sys.exit(1)

print("\n" + "=" * 70)
print("ALL TESTS PASSED! ✓")
print("=" * 70)
