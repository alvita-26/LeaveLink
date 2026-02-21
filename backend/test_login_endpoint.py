#!/usr/bin/env python
"""
Test login endpoint directly
"""
import requests
import json

BASE_URL = "http://localhost:8000/api/student"

print("=" * 70)
print("TESTING LOGIN ENDPOINT")
print("=" * 70)

# First, check with a valid user from earlier test
test_cases = [
    {'email': 'john.doe@example.com', 'password': 'student123', 'desc': 'Valid user'},
    {'email': 'finalvalidation20260130121429@example.com', 'password': 'FinalValidation@123', 'desc': 'Recently created user'},
    {'email': 'nonexistent@test.com', 'password': 'test123', 'desc': 'Non-existent user (should fail)'},
]

for test in test_cases:
    print(f"\n{test['desc']}")
    print("-" * 70)
    print(f"Email: {test['email']}")
    print(f"Password: {test['password']}")
    
    try:
        resp = requests.post(
            f"{BASE_URL}/login/",
            json={'email': test['email'], 'password': test['password']},
            timeout=10
        )
        
        print(f"Status: {resp.status_code}")
        print(f"Response: {json.dumps(resp.json(), indent=2)}")
        
    except Exception as e:
        print(f"Error: {e}")

print("\n" + "=" * 70)
