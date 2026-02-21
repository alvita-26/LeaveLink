#!/usr/bin/env python
"""
Complete frontend-backend integration test
Tests the entire login flow exactly as the frontend does it
"""
import requests
import json
import time

def test_login_flow():
    BASE_URL = "http://localhost:8000/api/student"
    
    print("\n" + "="*80)
    print("FRONTEND-BACKEND LOGIN INTEGRATION TEST")
    print("="*80)
    
    # Test users
    test_cases = [
        {
            'name': 'Valid Student User',
            'email': 'john.doe@example.com',
            'password': 'student123',
            'should_succeed': True
        },
        {
            'name': 'Admin Credentials (Frontend Only)',
            'email': 'admin123@gmail.com',
            'password': 'admin123',
            'should_succeed': False  # This is handled by frontend directly
        },
        {
            'name': 'Wrong Password',
            'email': 'john.doe@example.com',
            'password': 'wrongpassword',
            'should_succeed': False
        },
        {
            'name': 'Non-existent User',
            'email': 'doesnotexist@test.com',
            'password': 'test123',
            'should_succeed': False
        },
    ]
    
    for i, test_case in enumerate(test_cases, 1):
        print(f"\n[TEST {i}] {test_case['name']}")
        print("-" * 80)
        
        payload = {
            'email': test_case['email'],
            'password': test_case['password']
        }
        
        print(f"Email:    {test_case['email']}")
        print(f"Password: {'*' * len(test_case['password'])}")
        
        # Skip admin credentials for API test (frontend handles it directly)
        if test_case['email'] == 'admin123@gmail.com':
            print(f"\n⊘ Skipping API test (Admin handled by frontend)")
            continue
        
        try:
            response = requests.post(
                f"{BASE_URL}/login/",
                json=payload,
                headers={'Content-Type': 'application/json'},
                timeout=10
            )
            
            status = response.status_code
            data = response.json()
            
            print(f"\nStatus Code: {status}")
            
            if status == 200:
                if test_case['should_succeed']:
                    print(f"✓ PASS - Login succeeded as expected")
                    print(f"  Token: {data['token'][:20]}...")
                    print(f"  User: {data['user']['email']}")
                    print(f"  Role: {data['user']['role']}")
                    print(f"  Student Profile: {'✓ Present' if 'student' in data else '✗ Missing'}")
                else:
                    print(f"✗ FAIL - Login succeeded but should have failed")
            elif status == 401:
                if not test_case['should_succeed']:
                    print(f"✓ PASS - Login failed as expected")
                    print(f"  Error: {data.get('error', 'No error message')}")
                else:
                    print(f"✗ FAIL - Login failed but should have succeeded")
                    print(f"  Error: {data.get('error', 'Unknown error')}")
            else:
                print(f"✗ FAIL - Unexpected status code")
                print(f"  Response: {json.dumps(data, indent=2)}")
                
        except requests.exceptions.ConnectionError as e:
            print(f"\n✗ ERROR - Cannot connect to backend")
            print(f"  Ensure Django server is running: python manage.py runserver 8000")
        except requests.exceptions.Timeout:
            print(f"\n✗ ERROR - Request timeout")
        except Exception as e:
            print(f"\n✗ ERROR - {type(e).__name__}: {e}")
    
    # Test response format
    print(f"\n[FINAL CHECK] Response Format Validation")
    print("-" * 80)
    
    try:
        response = requests.post(
            f"{BASE_URL}/login/",
            json={'email': 'john.doe@example.com', 'password': 'student123'},
            timeout=10
        )
        
        if response.status_code == 200:
            data = response.json()
            required_fields = ['token', 'user']
            user_required = ['id', 'email', 'first_name', 'last_name', 'role']
            
            all_valid = True
            
            for field in required_fields:
                if field in data:
                    print(f"✓ Response contains '{field}'")
                else:
                    print(f"✗ Response missing '{field}'")
                    all_valid = False
            
            for field in user_required:
                if field in data.get('user', {}):
                    print(f"✓ User contains '{field}'")
                else:
                    print(f"✗ User missing '{field}'")
                    all_valid = False
            
            if all_valid:
                print(f"\n✓ All required fields present!")
        else:
            print(f"✗ Cannot validate - login returned status {response.status_code}")
            
    except Exception as e:
        print(f"✗ Error validating response: {e}")
    
    print("\n" + "="*80)
    print("TEST COMPLETE")
    print("="*80)
    print("\nFRONTEND DEBUGGING INSTRUCTIONS:")
    print("1. Open http://localhost:5174 in browser")
    print("2. Press F12 to open DevTools")
    print("3. Go to Console tab")
    print("4. Look for [LOGIN], [API], or [AUTH API] messages")
    print("5. Try logging in with: john.doe@example.com / student123")
    print("6. Copy any error messages from console")
    print("\nBACKEND DEBUGGING INSTRUCTIONS:")
    print("1. Check terminal where 'python manage.py runserver 8000' is running")
    print("2. Look for [LOGIN ATTEMPT], [LOGIN SUCCESS], [LOGIN ERROR] messages")
    print("3. Note any exceptions or error traces")
    print("\n" + "="*80 + "\n")

if __name__ == '__main__':
    test_login_flow()
