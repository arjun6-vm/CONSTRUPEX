import requests
import json

BASE_URL = "http://localhost:5000/api"

def test_jwt_flow():
    """Test complete JWT authentication flow"""
    print("Testing JWT Authentication Flow")
    print("=" * 35)

    # Step 1: Login and get token
    print("1. Logging in...")
    login_data = {"username": "vasee", "password": "vasee123"}
    login_response = requests.post(f"{BASE_URL}/auth/login", json=login_data)

    print(f"   Login Status: {login_response.status_code}")
    if login_response.status_code != 200:
        print(f"   Login failed: {login_response.text}")
        return False

    login_result = login_response.json()
    token = login_result.get('access_token')
    user = login_result.get('user')

    print(f"   ✓ Got token: {token[:20]}...")
    print(f"   ✓ User: {user['username']}")

    # Step 2: Test protected endpoint with token
    print("\n2. Testing protected endpoint...")
    headers = {"Authorization": f"Bearer {token}"}
    projects_response = requests.get(f"{BASE_URL}/projects", headers=headers)

    print(f"   Projects Status: {projects_response.status_code}")
    if projects_response.status_code == 200:
        projects = projects_response.json()
        print(f"   ✓ Got {len(projects)} projects")
        return True
    else:
        print(f"   ✗ Failed: {projects_response.text}")
        return False

def test_frontend_headers():
    """Test what headers the frontend is sending"""
    print("\n3. Testing frontend request simulation...")

    # Simulate what the frontend should be sending
    token = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJmcmVzaCI6ZmFsc2UsImlhdCI6MTY5ODUwMDAwMCwianRpIjoiZjEwMDAwMDAtMDAwMC0wMDAwLTAwMDAtMDAwMDAwMDAwMDAwIiwibmJmIjoxNjk4NTAwMDAwLCJ0eXBlIjoiYWNjZXNzIiwic3ViIjoiMSIsImV4cCI6MTY5ODUwMzYwMH0.example"

    headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json"
    }

    # Test with a mock token first
    response = requests.get(f"{BASE_URL}/projects", headers=headers)
    print(f"   Mock token test: {response.status_code}")

    if response.status_code == 422:
        print("   ✓ 422 error confirms JWT validation is working")
        print("   ✓ This means the real token should work if properly formatted")
    elif response.status_code == 401:
        print("   ✓ 401 error - token is invalid/expired")
    else:
        print(f"   Response: {response.text}")

def main():
    print("JWT Authentication Test Suite")
    print("=" * 40)

    # Test 1: Complete JWT flow
    jwt_success = test_jwt_flow()

    # Test 2: Frontend header simulation
    test_frontend_headers()

    print("\n" + "=" * 40)
    if jwt_success:
        print("✅ JWT Authentication: WORKING")
        print("✅ Backend API: FUNCTIONAL")
        print("\n🎉 The issue is likely in the frontend token handling!")
    else:
        print("❌ JWT Authentication: FAILED")
        print("❌ Backend API: NOT WORKING")

if __name__ == "__main__":
    main()
