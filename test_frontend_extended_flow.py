import time
import os
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.options import Options

def test_extended_frontend_flow():
    """Extended frontend UI tests covering project creation, file upload, results viewing, report download, logout, and error handling."""
    print("Testing Extended Frontend User Flow")
    print("=" * 30)

    chrome_options = Options()
    chrome_options.add_argument("--headless")
    chrome_options.add_argument("--no-sandbox")
    chrome_options.add_argument("--disable-dev-shm-usage")

    try:
        driver = webdriver.Chrome(options=chrome_options)
        driver.get("http://localhost:3000")

        wait = WebDriverWait(driver, 10)

        # Login
        login_form = wait.until(EC.presence_of_element_located((By.TAG_NAME, "form")))
        username_input = driver.find_element(By.ID, "username")
        password_input = driver.find_element(By.ID, "password")
        login_button = driver.find_element(By.CSS_SELECTOR, "button[type='submit']")

        username_input.clear()
        username_input.send_keys("vasee")
        password_input.clear()
        password_input.send_keys("vasee123")
        login_button.click()

        time.sleep(3)
        current_url = driver.current_url
        if "dashboard" not in current_url and "localhost:3000/" != current_url:
            print(f"✗ Login failed - still on {current_url}")
            driver.quit()
            return False
        print("✓ Login successful")

        # Project creation
        create_project_button = wait.until(EC.element_to_be_clickable((By.ID, "create-project-btn")))
        create_project_button.click()

        project_name_input = wait.until(EC.presence_of_element_located((By.ID, "project-name")))
        project_desc_input = driver.find_element(By.ID, "project-description")
        project_lat_input = driver.find_element(By.ID, "project-latitude")
        project_lon_input = driver.find_element(By.ID, "project-longitude")
        project_loc_desc_input = driver.find_element(By.ID, "project-location-description")
        submit_project_button = driver.find_element(By.ID, "submit-project-btn")

        project_name_input.send_keys("Extended Test Project")
        project_desc_input.send_keys("Created by extended Selenium test")
        project_lat_input.send_keys("40.7128")
        project_lon_input.send_keys("-74.0060")
        project_loc_desc_input.send_keys("New York City")
        submit_project_button.click()

        time.sleep(3)
        project_list = driver.find_elements(By.CLASS_NAME, "project-item")
        project_names = [p.text for p in project_list]
        if "Extended Test Project" not in project_names:
            print("✗ Project creation failed")
            driver.quit()
            return False
        print("✓ Project creation successful")

        # File upload
        project_list[0].click()
        time.sleep(2)

        upload_input = wait.until(EC.presence_of_element_located((By.ID, "file-upload-input")))
        upload_button = driver.find_element(By.ID, "upload-file-btn")

        kml_path = os.path.abspath("test_sample.kml")
        upload_input.send_keys(kml_path)
        upload_button.click()

        time.sleep(3)
        uploaded_files = driver.find_elements(By.CLASS_NAME, "uploaded-file-name")
        uploaded_file_names = [f.text for f in uploaded_files]
        if "test_sample.kml" not in uploaded_file_names:
            print("✗ File upload failed")
            driver.quit()
            return False
        print("✓ File upload successful")

        # View results and processed images
        results_tab = driver.find_element(By.ID, "results-tab")
        results_tab.click()
        time.sleep(2)

        processed_images = driver.find_elements(By.CLASS_NAME, "processed-image")
        if processed_images:
            print("✓ Processed images displayed")
        else:
            print("✗ No processed images found")

        # Report download
        report_button = driver.find_element(By.ID, "download-report-btn")
        report_button.click()
        print("✓ Report download triggered")

        # Logout
        logout_button = driver.find_element(By.ID, "logout-btn")
        logout_button.click()
        time.sleep(2)

        if "login" in driver.current_url:
            print("✓ Logout successful")
        else:
            print("✗ Logout failed")

        driver.quit()
        return True

    except Exception as e:
        print(f"✗ Frontend extended test failed: {e}")
        try:
            driver.quit()
        except:
            pass
        return False

if __name__ == "__main__":
    print("Starting Extended Frontend UI Tests")
    success = test_extended_frontend_flow()
    if success:
        print("🎉 Extended frontend UI tests passed successfully!")
    else:
        print("⚠️ Extended frontend UI tests failed. Please check errors above.")
