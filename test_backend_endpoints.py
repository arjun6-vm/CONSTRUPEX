import requests
import json

BASE_URL = "http://localhost:5000/api"

def test_health():
    """Test health endpoint"""
    try:
        response = requests.get(f"{BASE_URL}/health")
        print(f"Health Check: {response.status_code}")
        if response.status_code == 200:
            print("✓ Health endpoint working")
            return True
        else:
            print("✗ Health endpoint failed")
            return False
    except Exception as e:
        print(f"✗ Health check error: {e}")
        return False

def test_login():
    """Test login endpoint"""
    try:
        data = {"username": "arjun", "password": "Unknown@6"}
        response = requests.post(f"{BASE_URL}/auth/login", json=data)
        print(f"Login: {response.status_code}")
        if response.status_code == 200:
            result = response.json()
            print("✓ Login successful")
            print(f"  Token: {result.get('access_token')[:20]}...")
            return result.get('access_token')
        else:
            print(f"✗ Login failed: {response.text}")
            return None
    except Exception as e:
        print(f"✗ Login error: {e}")
        return None

def test_register():
    """Test register endpoint"""
    try:
        data = {
            "username": "testuser",
            "email": "test@example.com",
            "password": "test123"
        }
        response = requests.post(f"{BASE_URL}/auth/register", json=data)
        print(f"Register: {response.status_code}")
        if response.status_code == 201:
            print("✓ Registration successful")
            return True
        else:
            print(f"✗ Registration failed: {response.text}")
            return False
    except Exception as e:
        print(f"✗ Registration error: {e}")
        return False

def test_protected_endpoint(token):
    """Test protected projects endpoint"""
    try:
        headers = {"Authorization": f"Bearer {token}"}
        response = requests.get(f"{BASE_URL}/projects", headers=headers)
        print(f"Protected Projects: {response.status_code}")
        if response.status_code == 200:
            print("✓ Protected endpoint accessible")
            projects = response.json()
            print(f"  Found {len(projects)} projects")
            return True
        else:
            print(f"✗ Protected endpoint failed: {response.text}")
            return False
    except Exception as e:
        print(f"✗ Protected endpoint error: {e}")
        return False

def main():
    print("Testing Backend Endpoints")
    print("=" * 30)

    # Test health
    health_ok = test_health()
    print()

    # Test login
    token = test_login()
    print()

    # Test register
    register_ok = test_register()
    print()

    # Test protected endpoint if login successful
    if token:
        protected_ok = test_protected_endpoint(token)
    else:
        protected_ok = False
        print("✗ Skipping protected endpoint test (no token)")

    print()
    print("Summary:")
    print(f"Health: {'PASS' if health_ok else 'FAIL'}")
    print(f"Login: {'PASS' if token else 'FAIL'}")
    print(f"Register: {'PASS' if register_ok else 'FAIL'}")
    print(f"Protected: {'PASS' if protected_ok else 'FAIL'}")

    all_pass = health_ok and token and register_ok and protected_ok
    print(f"\nOverall: {'ALL TESTS PASSED' if all_pass else 'SOME TESTS FAILED'}")

if __name__ == "__main__":
    main()
