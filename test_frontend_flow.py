import time
import requests
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.options import Options

def test_frontend_flow():
    """Test the complete frontend user flow"""
    print("Testing Frontend User Flow")
    print("=" * 30)

    # Set up Chrome options for headless mode
    chrome_options = Options()
    chrome_options.add_argument("--headless")
    chrome_options.add_argument("--no-sandbox")
    chrome_options.add_argument("--disable-dev-shm-usage")

    try:
        # Initialize the browser
        driver = webdriver.Chrome(options=chrome_options)
        driver.get("http://localhost:3000")

        print("✓ Browser opened successfully")
        print(f"✓ Page title: {driver.title}")

        # Wait for the page to load
        wait = WebDriverWait(driver, 10)

        # Check if we're on the login page
        try:
            login_form = wait.until(EC.presence_of_element_located((By.TAG_NAME, "form")))
            print("✓ Login form found")
        except:
            print("✗ Login form not found")
            return False

        # Try to find login elements
        try:
            username_input = driver.find_element(By.ID, "username")
            password_input = driver.find_element(By.ID, "password")
            login_button = driver.find_element(By.CSS_SELECTOR, "button[type='submit']")
            print("✓ Login form elements found")
        except Exception as e:
            print(f"✗ Login form elements not found: {e}")
            return False

        # Test login with valid credentials
        try:
            username_input.clear()
            username_input.send_keys("vasee")
            password_input.clear()
            password_input.send_keys("vasee123")

            # Click login button
            login_button.click()

            # Wait for redirect or dashboard
            time.sleep(3)

            # Check if we're redirected to dashboard
            current_url = driver.current_url
            if "dashboard" in current_url or "localhost:3000/" == current_url:
                print("✓ Login successful - redirected to dashboard")
                success = True
            else:
                print(f"✗ Login failed - still on {current_url}")
                success = False

        except Exception as e:
            print(f"✗ Login test failed: {e}")
            success = False

        driver.quit()
        return success

    except Exception as e:
        print(f"✗ Browser test failed: {e}")
        return False

def test_servers_running():
    """Test if both servers are running"""
    print("Testing Server Status")
    print("=" * 20)

    # Test backend
    try:
        response = requests.get("http://localhost:5000/api/health", timeout=5)
        if response.status_code == 200:
            print("✓ Backend server running")
            backend_ok = True
        else:
            print(f"✗ Backend server error: {response.status_code}")
            backend_ok = False
    except:
        print("✗ Backend server not accessible")
        backend_ok = False

    # Test frontend (basic connectivity)
    try:
        response = requests.get("http://localhost:3000", timeout=5)
        if response.status_code == 200:
            print("✓ Frontend server running")
            frontend_ok = True
        else:
            print(f"✗ Frontend server error: {response.status_code}")
            frontend_ok = False
    except:
        print("✗ Frontend server not accessible")
        frontend_ok = False

    return backend_ok and frontend_ok

def main():
    print("Comprehensive Application Test")
    print("=" * 40)

    # Test server status
    servers_ok = test_servers_running()
    print()

    if not servers_ok:
        print("❌ Servers not running properly - cannot proceed with frontend tests")
        return

    # Test frontend flow
    frontend_ok = test_frontend_flow()
    print()

    # Summary
    print("Test Summary:")
    print(f"Servers: {'PASS' if servers_ok else 'FAIL'}")
    print(f"Frontend Flow: {'PASS' if frontend_ok else 'FAIL'}")

    if servers_ok and frontend_ok:
        print("\n🎉 ALL TESTS PASSED - Application is working correctly!")
    else:
        print("\n⚠️  SOME TESTS FAILED - Check the issues above")

if __name__ == "__main__":
    main()
