import requests
import json

BASE_URL = "http://localhost:8000/api/student/students/"
# Assuming we have a student with ID 1 for testing (user should adjust if needed)
STUDENT_ID = 1 
# We need an admin token. I'll try to find one or the user can provide.
# For now, I'll just try to hit it and see the error (401 vs 403 vs 404 vs 500)
TOKEN = "YOUR_TOKEN_HERE" 

def test_update():
    url = f"{BASE_URL}{STUDENT_ID}/"
    headers = {
        "Authorization": f"Token {TOKEN}",
        "Content-Type": "application/json"
    }
    data = {
        "first_name": "Test",
        "last_name": "User",
        "department": "bca",
        "semester": 3
    }
    
    print(f"Testing PATCH to {url}...")
    try:
        response = requests.patch(url, headers=headers, json=data)
        print(f"Status Code: {response.status_code}")
        print(f"Response Body: {response.text}")
    except Exception as e:
        print(f"Request failed: {e}")

if __name__ == "__main__":
    print("This script is for manual verification if needed.")
    # test_update()
