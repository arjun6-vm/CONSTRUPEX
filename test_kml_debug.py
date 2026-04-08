#!/usr/bin/env python3
"""
Debug KML prediction endpoint
"""

import requests
import json

BASE_URL = "http://localhost:5000/api"

def debug_kml_prediction():
    """Debug the KML prediction by checking what data is being processed"""
    print("Debugging KML Prediction Endpoint")
    print("=" * 40)

    # Login
    data = {"username": "vasee", "password": "vasee123"}
    response = requests.post(f"{BASE_URL}/auth/login", json=data)
    if response.status_code != 200:
        print("✗ Failed to login")
        return

    token = response.json().get('access_token')
    headers = {"Authorization": f"Bearer {token}"}

    # Create test project
    project_data = {
        "name": "Debug Project",
        "description": "Project for debugging KML prediction",
        "latitude": 40.7128,
        "longitude": -74.0060
    }
    response = requests.post(f"{BASE_URL}/projects", json=project_data, headers=headers)
    if response.status_code != 201:
        print("✗ Failed to create project")
        return

    project_id = response.json().get('id')
    print(f"✓ Created project: {project_id}")

    # Create test KML content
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
  </Document>
</kml>'''

    # Upload KML
    import io
    files = {'file': ('debug.kml', io.BytesIO(kml_content.encode()), 'application/vnd.google-earth.kml+xml')}
    data = {'file_type': 'kml'}
    response = requests.post(f"{BASE_URL}/projects/{project_id}/upload",
                           files=files, data=data, headers=headers)

    if response.status_code != 201:
        print(f"✗ Failed to upload KML: {response.text}")
        return

    file_id = response.json()['file_info']['id']
    print(f"✓ Uploaded KML: {file_id}")

    # Now test prediction
    response = requests.post(f"{BASE_URL}/projects/{project_id}/kml/{file_id}/predict",
                           headers=headers)

    print(f"Prediction response status: {response.status_code}")
    if response.status_code == 200:
        result = response.json()
        print("Prediction result:")
        print(json.dumps(result, indent=2))
    else:
        print(f"✗ Prediction failed: {response.text}")

    # Cleanup
    requests.delete(f"{BASE_URL}/projects/{project_id}", headers=headers)

if __name__ == "__main__":
    debug_kml_prediction()
