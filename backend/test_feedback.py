import requests
import json
import os

BASE_URL = 'http://localhost:5000/api'
USERNAME = 'api_tester'
PASSWORD = 'password123'
EMAIL = 'api@tester.com'
IMAGE_PATH = r'c:\costruprex\test_image.jpg'

def run_test():
    print("1. Logging in...")
    resp = requests.post(f"{BASE_URL}/auth/login", json={
        "username": USERNAME, "password": PASSWORD
    })
    token = resp.json().get('access_token')
    headers = {'Authorization': f'Bearer {token}'}
    
    # Get all projects
    print("2. Getting projects to find a valid result_id...")
    projects_resp = requests.get(f"{BASE_URL}/projects", headers=headers)
    projects = projects_resp.json()
    
    if not projects:
        print("No projects found, run e2e test first")
        return
        
    project_id = projects[0]['id']
    print(f"Using Project ID: {project_id}")
    
    # Get project details to find a result
    proj_resp = requests.get(f"{BASE_URL}/projects/{project_id}", headers=headers)
    project_data = proj_resp.json()
    
    results = project_data.get('results', [])
    if not results:
        print("No results found in project!")
        return
        
    result_id = results[0]['id']
    print(f"Using Result ID: {result_id}")
    
    # Send feedback
    print("3. Sending 'confirmed' feedback for index 0...")
    feedback_resp = requests.post(
        f"{BASE_URL}/projects/{project_id}/results/{result_id}/feedback",
        headers=headers,
        json={"item_index": 0, "status": "confirmed"}
    )
    
    print(f"Feedback Response: {feedback_resp.status_code}")
    print(json.dumps(feedback_resp.json(), indent=2))
    
    # Generate PDF Report
    print("4. Testing PDF Report Generation...")
    pdf_resp = requests.post(
        f"{BASE_URL}/projects/{project_id}/generate-report",
        headers=headers,
        json={"report_type": "pdf"}
    )
    
    if pdf_resp.status_code == 200:
        with open('test_report.pdf', 'wb') as f:
            f.write(pdf_resp.content)
        print("PDF report generated successfully!")
    else:
        print(f"PDF generation failed: {pdf_resp.status_code}")
        print(pdf_resp.text)

if __name__ == "__main__":
    run_test()
