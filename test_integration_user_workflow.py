import time
import json
import requests
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.options import Options

BACKEND_URL = "http://localhost:5000"
FRONTEND_URL = "http://localhost:3000"

def api_login(username, password):
    response = requests.post(f"{BACKEND_URL}/api/auth/login", json={"username": username, "password": password})
    if response.status_code == 200:
        return response.json().get("access_token")
    return None

def create_project(token, project_data):
    headers = {"Authorization": f"Bearer {token}"}
    response = requests.post(f"{BACKEND_URL}/api/projects", json=project_data, headers=headers)
    if response.status_code == 201:
        return response.json().get("id")
    return None

def upload_file(token, project_id, file_path, file_type):
    headers = {"Authorization": f"Bearer {token}"}
    with open(file_path, "rb") as f:
        files = {"file": (file_path, f)}
        data = {"file_type": file_type}
        response = requests.post(f"{BACKEND_URL}/api/projects/{project_id}/upload", headers=headers, files=files, data=data)
        if response.status_code == 201:
            return response.json().get("file_id")
    return None

def run_integration_test():
    print("Starting Integration Test: Full User Workflow")
    print("=" * 50)

    # Step 1: API login
    token = api_login("vasee", "vasee123")
    if not token:
        print("❌ API login failed")
        return False
    print("✓ API login successful")

    # Step 2: Create project via API
    project_data = {
        "name": "Integration Test Project",
        "description": "Created during integration test",
        "latitude": 40.7128,
        "longitude": -74.0060,
        "location_description": "New York City"
    }
    project_id = create_project(token, project_data)
    if not project_id:
        print("❌ Project creation failed")
        return False
    print(f"✓ Project created with ID: {project_id}")

    # Step 3: Upload KML file via API
    file_id = upload_file(token, project_id, "test_sample.kml", "kml")
    if not file_id:
        print("❌ File upload failed")
        return False
    print(f"✓ File uploaded with ID: {file_id}")

    # Step 4: Frontend UI test with Selenium
    chrome_options = Options()
    chrome_options.add_argument("--headless")
    chrome_options.add_argument("--no-sandbox")
    chrome_options.add_argument("--disable-dev-shm-usage")

    try:
        driver = webdriver.Chrome(options=chrome_options)
        driver.get(FRONTEND_URL)

        wait = WebDriverWait(driver, 10)

        # Login UI
        username_input = wait.until(EC.presence_of_element_located((By.ID, "username")))
        password_input = driver.find_element(By.ID, "password")
        login_button = driver.find_element(By.CSS_SELECTOR, "button[type='submit']")

        username_input.clear()
        username_input.send_keys("vasee")
        password_input.clear()
        password_input.send_keys("vasee123")
        login_button.click()

        time.sleep(3)
        if "dashboard" not in driver.current_url and FRONTEND_URL != driver.current_url:
            print("❌ Frontend login failed")
            driver.quit()
            return False
        print("✓ Frontend login successful")

        # Navigate to project details
        project_items = wait.until(EC.presence_of_all_elements_located((By.CLASS_NAME, "project-item")))
        project_found = False
        for item in project_items:
            if "Integration Test Project" in item.text:
                item.click()
                project_found = True
                break
        if not project_found:
            print("❌ Project not found in frontend list")
            driver.quit()
            return False
        print("✓ Project found in frontend")

        time.sleep(2)

        # Check uploaded file presence
        uploaded_files = driver.find_elements(By.CLASS_NAME, "uploaded-file-name")
        if not any("test_sample.kml" in f.text for f in uploaded_files):
            print("❌ Uploaded file not found in frontend")
            driver.quit()
            return False
        print("✓ Uploaded file visible in frontend")

        # Additional UI interactions can be added here (e.g., results viewing, report download)

        driver.quit()
        print("🎉 Integration test passed successfully")
        return True

    except Exception as e:
        print(f"❌ Integration test failed: {e}")
        try:
            driver.quit()
        except:
            pass
        return False

if __name__ == "__main__":
    success = run_integration_test()
    if not success:
        exit(1)
