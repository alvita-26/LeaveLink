#!/usr/bin/env python
"""
Complete login flow test with detailed diagnostics
"""
import requests
import json
import sys

BASE_URL = "http://localhost:8000/api/student"

print("=" * 80)
print("COMPLETE LOGIN FLOW DIAGNOSTICS")
print("=" * 80)

# Step 1: Check backend is accessible
print("\n[STEP 1] Checking if backend is accessible...")
print("-" * 80)

try:
    resp = requests.get("http://localhost:8000/", timeout=5)
    print(f"✓ Backend is accessible (Status: {resp.status_code})")
except requests.exceptions.ConnectionError:
    print("✗ CRITICAL: Cannot connect to backend at http://localhost:8000")
    print("  Please ensure Django server is running: python manage.py runserver 8000")
    sys.exit(1)
except Exception as e:
    print(f"✗ Error checking backend: {e}")
    sys.exit(1)

# Step 2: Test login endpoint accessibility
print("\n[STEP 2] Checking login endpoint accessibility...")
print("-" * 80)

try:
    resp = requests.options(f"{BASE_URL}/login/", timeout=5)
    print(f"✓ Login endpoint is accessible (Status: {resp.status_code})")
except Exception as e:
    print(f"✗ Error accessing login endpoint: {e}")

# Step 3: Test with wrong credentials
print("\n[STEP 3] Testing with wrong credentials...")
print("-" * 80)

wrong_login = {
    'email': 'wrong@example.com',
    'password': 'wrongpassword'
}

print(f"Payload: {wrong_login}")

try:
    resp = requests.post(f"{BASE_URL}/login/", json=wrong_login, timeout=5)
    
    if resp.status_code == 401:
        print(f"✓ Correctly returned 401 Unauthorized")
        print(f"  Error message: {resp.json().get('error')}")
    else:
        print(f"✗ Unexpected status code: {resp.status_code}")
        print(f"  Response: {resp.json()}")
except Exception as e:
    print(f"✗ Error: {e}")

# Step 4: Test with valid credentials
print("\n[STEP 4] Testing with valid credentials...")
print("-" * 80)

valid_login = {
    'email': 'john.doe@example.com',
    'password': 'student123'
}

print(f"Payload: {valid_login}")

try:
    resp = requests.post(f"{BASE_URL}/login/", json=valid_login, timeout=5)
    
    print(f"Status Code: {resp.status_code}")
    
    if resp.status_code == 200:
        data = resp.json()
        print(f"✓ Login successful!")
        print(f"  Token: {data['token'][:20]}...")
        print(f"  User: {data['user']['email']}")
        print(f"  Role: {data['user']['role']}")
        print(f"  Has Student Profile: {'student' in data}")
        
        if 'student' in data:
            print(f"  Student Details:")
            print(f"    - Register Number: {data['student']['register_number']}")
            print(f"    - Department: {data['student']['department']}")
            print(f"    - Semester: {data['student']['semester']}")
    else:
        print(f"✗ Login failed with status {resp.status_code}")
        print(f"  Response: {json.dumps(resp.json(), indent=2)}")
except Exception as e:
    print(f"✗ Error: {e}")
    import traceback
    traceback.print_exc()

# Step 5: Test response format
print("\n[STEP 5] Validating response format...")
print("-" * 80)

try:
    resp = requests.post(f"{BASE_URL}/login/", json=valid_login, timeout=5)
    data = resp.json()
    
    required_fields = ['token', 'user']
    user_fields = ['id', 'email', 'first_name', 'last_name', 'role']
    
    all_good = True
    
    for field in required_fields:
        if field in data:
            print(f"✓ Response has '{field}' field")
        else:
            print(f"✗ Response missing '{field}' field")
            all_good = False
    
    for field in user_fields:
        if field in data.get('user', {}):
            print(f"✓ User has '{field}' field")
        else:
            print(f"✗ User missing '{field}' field")
            all_good = False
    
    if all_good:
        print("\n✓ All response fields are present and valid!")
    
except Exception as e:
    print(f"✗ Error validating response: {e}")

print("\n" + "=" * 80)
print("DIAGNOSTICS COMPLETE")
print("=" * 80)
print("\nNEXT STEPS:")
print("1. Verify both backend and frontend servers are running")
print("2. Check browser DevTools Console (F12) for [LOGIN] prefixed messages")
print("3. Check server terminal for [LOGIN ATTEMPT], [LOGIN SUCCESS], [LOGIN ERROR] messages")
print("4. Try logging in with: john.doe@example.com / student123")
print("\n" + "=" * 80)
