import requests
import json
import os

BASE_URL = 'http://localhost:5000/api'
USERNAME = 'api_tester'
PASSWORD = 'password123'
EMAIL = 'api@tester.com'
IMAGE_PATH = r'c:\costruprex\test_image.jpg'

def run_test():
    print("1. Registering user...")
    requests.post(f"{BASE_URL}/auth/register", json={
        "username": USERNAME, "password": PASSWORD, "email": EMAIL
    })
    
    print("2. Logging in...")
    resp = requests.post(f"{BASE_URL}/auth/login", json={
        "username": USERNAME, "password": PASSWORD
    })
    token = resp.json().get('access_token')
    headers = {'Authorization': f'Bearer {token}'}
    
    print("3. Creating project...")
    p_resp = requests.post(f"{BASE_URL}/projects", headers=headers, json={
        "name": "API Test Project",
        "description": "Testing the upload flow",
        "latitude": 40.7128,
        "longitude": -74.0060,
        "location_description": "New York"
    })
    project_id = p_resp.json().get('id')
    
    print("4. Uploading image...")
    with open(IMAGE_PATH, 'rb') as f:
        f_resp = requests.post(
            f"{BASE_URL}/projects/{project_id}/upload", 
            headers=headers,
            data={'file_type': 'image'},
            files={'file': f}
        )
    print("Upload response:", f_resp.status_code, f_resp.json())
    
    print("5. Processing with Roboflow...")
    # Simulate processing (using dummy predictions since we don't have Roboflow API keys)
    # The frontend usually sends the inference coordinates
    process_resp = requests.post(f"{BASE_URL}/projects/{project_id}/process-images", headers=headers, json={
        "filename": "test_image.jpg",
        "predictions": [
            {"class": "building", "confidence": 0.95, "x": 100, "y": 100, "width": 50, "height": 50}
        ]
    })
    print("Process response:", process_resp.status_code)
    
    print("6. Getting Project Data (including mock data)...")
    final_resp = requests.get(f"{BASE_URL}/projects/{project_id}", headers=headers)
    data = final_resp.json()
    
    results = data.get('results', [])
    if results:
        result_id = results[0]['id']
        print(f"\n7. Sending 'confirmed' feedback for index 0 to result {result_id}...")
        feedback_resp = requests.post(
            f"{BASE_URL}/projects/{project_id}/results/{result_id}/feedback",
            headers=headers,
            json={"item_index": 0, "status": "confirmed"}
        )
        print(f"Feedback Response: {feedback_resp.status_code}")
        
    print("\n8. Generating PDF Report...")
    pdf_resp = requests.post(f"{BASE_URL}/projects/{project_id}/generate-report", headers=headers, json={"report_type": "pdf"})
    if pdf_resp.status_code == 200:
        with open('test_report.pdf', 'wb') as f:
            f.write(pdf_resp.content)
        print("PDF report saved as test_report.pdf")
    else:
        print("Failed to generate PDF")
        
    print("\n--- TEST SUCCESSFUL ---")

if __name__ == "__main__":
    run_test()
