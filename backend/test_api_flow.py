#!/usr/bin/env python
"""
Test the exact registration flow as the API would do it
"""
import os
import sys
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'backend.settings')
django.setup()

from student.models import CustomUser, Student
from student.serializers import StudentRegistrationSerializer
from rest_framework.serializers import ValidationError

print("=" * 70)
print("SIMULATING REGISTRATION API CALL")
print("=" * 70)

# Clean up
test_email = "api.test@example.com"
test_reg = "APITEST001"
CustomUser.objects.filter(email=test_email).delete()
Student.objects.filter(register_number=test_reg).delete()

# Simulate what the view does
registration_data = {
    'user': {
        'email': test_email,
        'first_name': 'API',
        'last_name': 'Test',
    },
    'register_number': test_reg,
    'phone_number': '9999999999',
    'department': 'bca',
    'semester': 2,
    'parent_name': 'Parent API',
    'parent_email': 'parent.api@test.com',
    'parent_phone': '8888888888',
}

print("\n1. Creating serializer...")
serializer = StudentRegistrationSerializer(
    data=registration_data,
    context={'password': 'ApiTest@123'}
)

print("\n2. Validating serializer...")
if serializer.is_valid():
    print(f"✓ Validation passed")
    
    print("\n3. Saving to database...")
    try:
        student = serializer.save()
        print(f"✓ Student created: {student}")
        print(f"  - Student ID: {student.id}")
        print(f"  - User ID: {student.user.id}")
        print(f"  - Register #: {student.register_number}")
        print(f"  - Email: {student.user.email}")
        
        # Verify in database
        print("\n4. Verifying in database...")
        verified_student = Student.objects.get(register_number=test_reg)
        print(f"✓ Student found: {verified_student}")
        
        # Test login
        print("\n5. Testing login with new user...")
        from rest_framework.authtoken.models import Token
        token, _ = Token.objects.get_or_create(user=student.user)
        print(f"✓ Token created: {token.key[:20]}...")
        
        # Test leave application
        print("\n6. Testing leave application...")
        from student.views import LeaveRequestViewSet
        from datetime import date
        from student.models import LeaveRequest
        
        # Simulate perform_create
        try:
            user_student = Student.objects.get(user=student.user)
            print(f"✓ Student found for leave creation: {user_student}")
            
            leave = LeaveRequest.objects.create(
                student=user_student,
                leave_type='medical',
                from_date=date(2026, 2, 20),
                to_date=date(2026, 2, 22),
                reason='Test leave',
                status='pending'
            )
            print(f"✓ Leave created: {leave}")
            print(f"  - Leave ID: {leave.id}")
            print(f"  - Days: {leave.number_of_days}")
            
        except Student.DoesNotExist:
            print(f"✗ Student not found for leave creation!")
            sys.exit(1)
            
    except Exception as e:
        print(f"✗ Error during save: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
else:
    print(f"✗ Validation failed: {serializer.errors}")
    sys.exit(1)

print("\n" + "=" * 70)
print("ALL TESTS PASSED! ✓")
print("=" * 70)
