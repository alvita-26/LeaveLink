#!/usr/bin/env python
"""
Final validation test - Register new user and apply for leave
"""
import requests
import json
from datetime import datetime, timedelta

BASE_URL = "http://localhost:8000/api/student"

print("=" * 70)
print("FINAL VALIDATION TEST - COMPLETE WORKFLOW")
print("=" * 70)

# Generate unique email based on timestamp
timestamp = datetime.now().strftime("%Y%m%d%H%M%S")
test_email = f"finalvalidation{timestamp}@example.com"
test_reg = f"FINAL{timestamp[-6:]}"

print(f"\nTest User: {test_email}")
print(f"Register #: {test_reg}")

# Step 1: Register
print("\n1. REGISTERING USER")
print("-" * 70)

reg_data = {
    'first_name': 'Final',
    'last_name': 'Validation',
    'email': test_email,
    'password': 'FinalValidation@123',
    'register_number': test_reg,
    'phone_number': '9999999999',
    'department': 'bca',
    'semester': 3,
    'parent_name': 'Parent Final',
    'parent_email': f'parent.{test_email}',
    'parent_phone': '8888888888',
}

try:
    resp = requests.post(f"{BASE_URL}/register/", json=reg_data, timeout=10)
    if resp.status_code == 201:
        print(f"✓ Registration successful (Status: 201)")
        reg_response = resp.json()
        student_id = reg_response.get('id')
        print(f"  Student ID: {student_id}")
    else:
        print(f"✗ Registration failed (Status: {resp.status_code})")
        print(f"  Response: {resp.json()}")
        exit(1)
except Exception as e:
    print(f"✗ Error: {e}")
    exit(1)

# Step 2: Login
print("\n2. LOGGING IN")
print("-" * 70)

login_data = {
    'email': test_email,
    'password': 'FinalValidation@123'
}

try:
    resp = requests.post(f"{BASE_URL}/login/", json=login_data, timeout=10)
    if resp.status_code == 200:
        print(f"✓ Login successful (Status: 200)")
        login_response = resp.json()
        token = login_response.get('token')
        has_student = 'student' in login_response
        print(f"  Token: {token[:20]}...")
        print(f"  Student profile in response: {has_student}")
        if not has_student:
            print(f"✗ WARNING: Student profile missing from login response!")
    else:
        print(f"✗ Login failed (Status: {resp.status_code})")
        print(f"  Response: {resp.json()}")
        exit(1)
except Exception as e:
    print(f"✗ Error: {e}")
    exit(1)

# Step 3: Apply for leave
print("\n3. APPLYING FOR LEAVE")
print("-" * 70)

today = datetime.now().date()
from_date = (today + timedelta(days=5)).strftime('%Y-%m-%d')
to_date = (today + timedelta(days=7)).strftime('%Y-%m-%d')

leave_data = {
    'leave_type': 'medical',
    'from_date': from_date,
    'to_date': to_date,
    'reason': 'Final validation test leave application',
}

print(f"Payload: {json.dumps(leave_data, indent=2)}")

headers = {
    'Authorization': f'Token {token}',
    'Content-Type': 'application/json'
}

try:
    resp = requests.post(
        f"{BASE_URL}/leaves/",
        json=leave_data,
        headers=headers,
        timeout=10
    )
    
    if resp.status_code == 201:
        print(f"✓ Leave application successful (Status: 201)")
        leave_response = resp.json()
        print(f"  Leave ID: {leave_response.get('id')}")
        print(f"  Status: {leave_response.get('status')}")
        print(f"  Days: {leave_response.get('number_of_days')}")
        print(f"\n✓✓✓ ALL TESTS PASSED - API IS WORKING CORRECTLY! ✓✓✓")
    elif resp.status_code == 400:
        print(f"✗ Leave application failed with 400 Bad Request")
        error_data = resp.json()
        print(f"  Error: {error_data}")
        exit(1)
    else:
        print(f"✗ Leave application failed (Status: {resp.status_code})")
        print(f"  Response: {resp.json()}")
        exit(1)
        
except Exception as e:
    print(f"✗ Error: {e}")
    import traceback
    traceback.print_exc()
    exit(1)

print("\n" + "=" * 70)
