#!/usr/bin/env python3
"""
Test KML prediction endpoint integration with legal compliance system
"""

import requests
import json
import os

BASE_URL = "http://localhost:5000/api"

def login_and_get_token():
    """Login and get access token"""
    data = {"username": "vasee", "password": "vasee123"}
    response = requests.post(f"{BASE_URL}/auth/login", json=data)
    if response.status_code == 200:
        return response.json().get('access_token')
    return None

def create_test_project(token):
    """Create a test project for KML testing"""
    headers = {"Authorization": f"Bearer {token}"}
    data = {
        "name": "Test Legal Compliance Project",
        "description": "Project for testing legal compliance detection",
        "latitude": 40.7128,
        "longitude": -74.0060,
        "location_description": "New York City"
    }
    response = requests.post(f"{BASE_URL}/projects", json=data, headers=headers)
    if response.status_code == 201:
        return response.json().get('id')
    return None

def upload_test_kml(token, project_id):
    """Upload a test KML file"""
    headers = {"Authorization": f"Bearer {token}"}

    # Create a simple test KML content
    kml_content = '''<?xml version="1.0" encoding="UTF-8"?>
<kml xmlns="http://www.opengis.net/kml/2.2">
  <Document>
    <name>Test Constructions</name>
    <Placemark>
      <name>Legal Residential Building</name>
      <description>Approved residential construction with valid permit</description>
      <Point>
        <coordinates>-74.0060,40.7128</coordinates>
      </Point>
    </Placemark>
    <Placemark>
      <name>Illegal Commercial Building</name>
      <description>Unauthorized commercial development without permit</description>
      <Point>
        <coordinates>-74.0065,40.7125</coordinates>
      </Point>
    </Placemark>
    <Placemark>
      <name>High-Rise Construction</name>
      <description>15 story building requiring special permits</description>
      <Point>
        <coordinates>-74.0055,40.7130</coordinates>
      </Point>
    </Placemark>
  </Document>
</kml>'''

    # Save to temporary file
    temp_kml_path = "temp_test.kml"
    with open(temp_kml_path, 'w') as f:
        f.write(kml_content)

    # Upload the file
    with open(temp_kml_path, 'rb') as f:
        files = {'file': ('test_constructions.kml', f, 'application/vnd.google-earth.kml+xml')}
        data = {'file_type': 'kml'}
        response = requests.post(f"{BASE_URL}/projects/{project_id}/upload",
                               files=files, data=data, headers=headers)

    # Clean up temp file
    if os.path.exists(temp_kml_path):
        os.remove(temp_kml_path)

    if response.status_code == 201:
        result = response.json()
        return result['file_info']['id']
    return None

def test_kml_prediction(token, project_id, file_id):
    """Test KML prediction endpoint"""
    headers = {"Authorization": f"Bearer {token}"}

    response = requests.post(f"{BASE_URL}/projects/{project_id}/kml/{file_id}/predict",
                           headers=headers)

    print(f"KML Prediction: {response.status_code}")

    if response.status_code == 200:
        result = response.json()
        print("✓ KML prediction successful")

        # Analyze the results
        assessment = result.get('assessment', {})
        print(f"  Total constructions: {assessment.get('total_constructions', 0)}")
        print(f"  Legal constructions: {assessment.get('legal_constructions', 0)}")
        print(f"  Illegal constructions: {assessment.get('illegal_constructions', 0)}")
        print(f"  Requires inspection: {assessment.get('requires_inspection', 0)}")
        print(f"  Compliance rate: {assessment.get('compliance_rate', 0)}%")
        print(f"  Risk level: {assessment.get('risk_level', 'Unknown')}")

        # Check detailed analysis
        detailed = result.get('analysis_results', {}).get('detailed_analysis', [])
        if detailed:
            print("\n  Detailed Analysis:")
            for i, item in enumerate(detailed[:3], 1):  # Show first 3
                print(f"    {i}. {item.get('name', 'Unknown')}: {item.get('overall_status', 'Unknown')}")

        return True
    else:
        print(f"✗ KML prediction failed: {response.text}")
        return False

def cleanup_test_project(token, project_id):
    """Clean up test project"""
    headers = {"Authorization": f"Bearer {token}"}
    response = requests.delete(f"{BASE_URL}/projects/{project_id}", headers=headers)
    if response.status_code == 200:
        print("✓ Test project cleaned up")
        return True
    else:
        print(f"✗ Failed to cleanup test project: {response.text}")
        return False

def main():
    print("Testing KML Integration with Legal Compliance")
    print("=" * 50)

    # Login
    token = login_and_get_token()
    if not token:
        print("✗ Failed to login")
        return

    print("✓ Logged in successfully")

    # Create test project
    project_id = create_test_project(token)
    if not project_id:
        print("✗ Failed to create test project")
        return

    print(f"✓ Created test project: {project_id}")

    # Upload test KML
    file_id = upload_test_kml(token, project_id)
    if not file_id:
        print("✗ Failed to upload test KML")
        cleanup_test_project(token, project_id)
        return

    print(f"✓ Uploaded test KML: {file_id}")

    # Test KML prediction
    prediction_ok = test_kml_prediction(token, project_id, file_id)

    # Cleanup
    cleanup_ok = cleanup_test_project(token, project_id)

    print("\nSummary:")
    print(f"Login: PASS")
    print(f"Project Creation: PASS")
    print(f"KML Upload: PASS")
    print(f"KML Prediction: {'PASS' if prediction_ok else 'FAIL'}")
    print(f"Cleanup: {'PASS' if cleanup_ok else 'FAIL'}")

    all_pass = prediction_ok and cleanup_ok
    print(f"\nOverall: {'ALL TESTS PASSED' if all_pass else 'SOME TESTS FAILED'}")

if __name__ == "__main__":
    main()
