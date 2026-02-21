#!/usr/bin/env python
"""
Direct HTTP test of registration and leave endpoints
"""
import requests
import json
import time

BASE_URL = "http://localhost:8000/api/student"

print("=" * 70)
print("DIRECT HTTP API TEST")
print("=" * 70)

# Test 1: Register a new user
print("\n1. TESTING REGISTRATION ENDPOINT")
print("-" * 70)

reg_data = {
    'first_name': 'HTTP',
    'last_name': 'Test',
    'email': 'httptest@example.com',
    'password': 'HttpTest@123',
    'register_number': 'HTTPTEST001',
    'phone_number': '9999999999',
    'department': 'bca',
    'semester': 2,
    'parent_name': 'Parent HTTP',
    'parent_email': 'parent@httptest.com',
    'parent_phone': '8888888888',
}

try:
    response = requests.post(
        f"{BASE_URL}/register/",
        json=reg_data,
        timeout=10
    )
    
    print(f"Status Code: {response.status_code}")
    print(f"Response Headers: {dict(response.headers)}")
    print(f"Response Body:")
    print(json.dumps(response.json(), indent=2))
    
    if response.status_code == 201:
        reg_response = response.json()
        print(f"\n✓ Registration successful!")
        
        # Test 2: Login
        print("\n2. TESTING LOGIN ENDPOINT")
        print("-" * 70)
        
        login_data = {
            'email': 'httptest@example.com',
            'password': 'HttpTest@123'
        }
        
        login_response = requests.post(
            f"{BASE_URL}/login/",
            json=login_data,
            timeout=10
        )
        
        print(f"Status Code: {login_response.status_code}")
        print(f"Response:")
        login_json = login_response.json()
        print(json.dumps({
            'token': login_json.get('token', '?')[:20] + '...',
            'user': login_json.get('user', {}),
            'student': 'present' if 'student' in login_json else 'MISSING!'
        }, indent=2))
        
        if 'student' not in login_json:
            print("\n✗ ERROR: Student profile not in login response!")
            print("Full response:", login_json.keys())
        else:
            token = login_json['token']
            
            # Test 3: Apply for leave
            print("\n3. TESTING LEAVE APPLICATION ENDPOINT")
            print("-" * 70)
            
            leave_data = {
                'leave_type': 'medical',
                'from_date': '2026-02-25',
                'to_date': '2026-02-27',
                'reason': 'Medical appointment'
            }
            
            headers = {
                'Authorization': f'Token {token}',
                'Content-Type': 'application/json'
            }
            
            leave_response = requests.post(
                f"{BASE_URL}/leaves/",
                json=leave_data,
                headers=headers,
                timeout=10
            )
            
            print(f"Status Code: {leave_response.status_code}")
            print(f"Response:")
            print(json.dumps(leave_response.json(), indent=2))
            
            if leave_response.status_code == 201:
                print("\n✓ Leave application successful!")
            else:
                print(f"\n✗ Leave application failed with status {leave_response.status_code}")
                print(f"Response data: {leave_response.json()}")
    else:
        print(f"\n✗ Registration failed with status {response.status_code}")
        print(f"Error: {response.json()}")
        
except requests.exceptions.ConnectionError:
    print("✗ Connection error: Server not running on http://localhost:8000")
except requests.exceptions.Timeout:
    print("✗ Timeout: Server not responding")
except Exception as e:
    print(f"✗ Error: {e}")
    import traceback
    traceback.print_exc()

print("\n" + "=" * 70)
