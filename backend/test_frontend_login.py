#!/usr/bin/env python
"""
Test frontend login flow exactly as it happens
"""
import requests
import json

BASE_URL = "http://localhost:8000/api/student"

print("=" * 70)
print("SIMULATING FRONTEND LOGIN FLOW")
print("=" * 70)

# Test with credentials that should work
email = 'john.doe@example.com'
password = 'student123'

print(f"\nAttempting login with:")
print(f"  Email: {email}")
print(f"  Password: {password}")
print("-" * 70)

try:
    # Simulate frontend axios call
    print("\nSending POST to /login/ endpoint...")
    
    response = requests.post(
        f"{BASE_URL}/login/",
        json={'email': email, 'password': password},
        headers={'Content-Type': 'application/json'},
        timeout=10
    )
    
    print(f"\nResponse Status: {response.status_code}")
    print(f"Response Headers: {dict(response.headers)}")
    
    data = response.json()
    print(f"\nResponse Body:")
    print(json.dumps(data, indent=2))
    
    if response.status_code == 200:
        print("\n✓ LOGIN SUCCESSFUL")
        print(f"  Token: {data['token'][:20]}...")
        print(f"  User: {data['user']['email']}")
        print(f"  Role: {data['user']['role']}")
        if 'student' in data:
            print(f"  Student Profile: Present")
    else:
        print(f"\n✗ LOGIN FAILED")
        print(f"  Error: {data.get('error', 'Unknown error')}")
    
except requests.exceptions.RequestException as e:
    print(f"\n✗ REQUEST ERROR: {e}")
    if hasattr(e, 'response') and e.response is not None:
        print(f"Status: {e.response.status_code}")
        print(f"Response: {e.response.text}")
except json.JSONDecodeError as e:
    print(f"\n✗ JSON DECODE ERROR: {e}")
except Exception as e:
    print(f"\n✗ UNEXPECTED ERROR: {e}")
    import traceback
    traceback.print_exc()

print("\n" + "=" * 70)
