#!/usr/bin/env python
"""
Test with exact frontend payload to verify 400 error is fixed
"""
import requests
import json

BASE_URL = "http://localhost:8000/api/student"

print("=" * 70)
print("FINAL COMPREHENSIVE TEST - SIMULATING FRONTEND FLOW")
print("=" * 70)

# Register user
print("\n1. REGISTERING NEW USER")
print("-" * 70)

reg_data = {
    'first_name': 'Final',
    'last_name': 'Test',
    'email': 'finaltest@example.com',
    'password': 'FinalTest@123',
    'register_number': 'FINALTEST001',
    'phone_number': '9999999999',
    'department': 'bca',
    'semester': 2,
    'parent_name': 'Parent Final',
    'parent_email': 'parent@finaltest.com',
    'parent_phone': '8888888888',
}

response = requests.post(f"{BASE_URL}/register/", json=reg_data)
print(f"Status: {response.status_code}")

if response.status_code != 201:
    print(f"✗ Registration failed: {response.json()}")
    exit(1)

print("✓ Registration successful")

# Login
print("\n2. LOGGING IN")
print("-" * 70)

login_data = {
    'email': 'finaltest@example.com',
    'password': 'FinalTest@123'
}

response = requests.post(f"{BASE_URL}/login/", json=login_data)
print(f"Status: {response.status_code}")

if response.status_code != 200:
    print(f"✗ Login failed: {response.json()}")
    exit(1)

login_json = response.json()
token = login_json['token']
print(f"✓ Login successful, token: {token[:20]}...")

if 'student' not in login_json:
    print("✗ ERROR: Student profile missing in login response!")
    exit(1)

print(f"✓ Student profile found in login response")

# Apply for leave - EXACT FRONTEND PAYLOAD
print("\n3. APPLYING FOR LEAVE (EXACT FRONTEND PAYLOAD)")
print("-" * 70)

leave_data = {
    'leave_type': 'medical',
    'from_date': '2026-03-01',
    'to_date': '2026-03-03',
    'reason': 'Medical appointment',
}

print(f"Payload being sent:")
print(json.dumps(leave_data, indent=2))

headers = {
    'Authorization': f'Token {token}',
    'Content-Type': 'application/json'
}

response = requests.post(
    f"{BASE_URL}/leaves/",
    json=leave_data,
    headers=headers
)

print(f"\nStatus Code: {response.status_code}")
print(f"Response:")
response_json = response.json()
print(json.dumps(response_json, indent=2))

if response.status_code == 201:
    print("\n✓✓✓ LEAVE APPLICATION SUCCESSFUL! ✓✓✓")
    leave_id = response_json.get('id')
    leave_status = response_json.get('status')
    leave_days = response_json.get('number_of_days')
    print(f"  Leave ID: {leave_id}")
    print(f"  Status: {leave_status}")
    print(f"  Days: {leave_days}")
elif response.status_code == 400:
    print("\n✗ 400 Bad Request Error")
    print(f"Error details: {response_json}")
else:
    print(f"\n✗ Unexpected status code: {response.status_code}")

print("\n" + "=" * 70)
print("TEST COMPLETE")
print("=" * 70)
