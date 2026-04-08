#!/usr/bin/env python3
"""
Test script for file upload functionality
"""

import os
import requests
import json
from datetime import datetime

# Backend URL
BACKEND_URL = 'http://localhost:5000'

def test_file_upload():
    """Test file upload functionality"""
    print("📁 Testing File Upload Functionality")
    print("=" * 50)

    try:
        # First, create a test project
        print("🏗️  Creating test project...")

        # Mock user authentication - we'll need to login first
        login_data = {
            'username': 'vasee',
            'password': 'vasee123'
        }

        login_response = requests.post(f'{BACKEND_URL}/api/auth/login', json=login_data)
        if login_response.status_code != 200:
            print(f"❌ Login failed: {login_response.status_code}")
            return False

        access_token = login_response.json().get('access_token')
        if not access_token:
            print("❌ No access token received")
            return False

        print("✅ Login successful")

        # Create a test project
        project_data = {
            'name': 'Test Upload Project',
            'description': 'Project for testing file uploads',
            'latitude': 40.7128,
            'longitude': -74.0060,
            'location_description': 'New York City'
        }

        headers = {'Authorization': f'Bearer {access_token}'}
        project_response = requests.post(f'{BACKEND_URL}/api/projects', json=project_data, headers=headers)

        if project_response.status_code != 201:
            print(f"❌ Project creation failed: {project_response.status_code}")
            print(f"Response: {project_response.text}")
            return False

        project_id = project_response.json().get('id')
        print(f"✅ Test project created with ID: {project_id}")

        # Test file upload - create a sample KML file
        print("\n📤 Testing KML file upload...")

        # Create a sample KML file content
        kml_content = '''<?xml version="1.0" encoding="UTF-8"?>
<kml xmlns="http://www.opengis.net/kml/2.2">
  <Document>
    <Placemark>
      <name>Test Construction</name>
      <description>Test construction for upload</description>
      <Point>
        <coordinates>-74.0060,40.7128</coordinates>
      </Point>
    </Placemark>
  </Document>
</kml>'''

        # Save to temporary file
        temp_kml_path = 'test_upload.kml'
        with open(temp_kml_path, 'w', encoding='utf-8') as f:
            f.write(kml_content)

        # Upload the file
        with open(temp_kml_path, 'rb') as f:
            files = {'file': ('test_upload.kml', f, 'application/vnd.google-earth.kml+xml')}
            data = {'file_type': 'kml'}
            upload_response = requests.post(
                f'{BACKEND_URL}/api/projects/{project_id}/upload',
                files=files,
                data=data,
                headers=headers
            )

        # Clean up temp file
        if os.path.exists(temp_kml_path):
            os.remove(temp_kml_path)

        if upload_response.status_code != 201:
            print(f"❌ File upload failed: {upload_response.status_code}")
            print(f"Response: {upload_response.text}")
            return False

        upload_result = upload_response.json()
        file_id = upload_result.get('file_id')
        print(f"✅ KML file uploaded successfully with ID: {file_id}")

        # Test KML prediction
        print("\n🔍 Testing KML prediction...")
        predict_response = requests.post(
            f'{BACKEND_URL}/api/projects/{project_id}/kml/{file_id}/predict',
            headers=headers
        )

        if predict_response.status_code != 200:
            print(f"❌ KML prediction failed: {predict_response.status_code}")
            print(f"Response: {predict_response.text}")
            return False

        prediction_result = predict_response.json()
        print("✅ KML prediction completed successfully")
        print(f"   Assessment: {prediction_result.get('assessment', {}).get('compliance_rate', 0)}% compliance rate")

        # Clean up - delete the test project
        print("\n🧹 Cleaning up test project...")
        delete_response = requests.delete(f'{BACKEND_URL}/api/projects/{project_id}', headers=headers)
        if delete_response.status_code == 200:
            print("✅ Test project deleted successfully")
        else:
            print(f"⚠️  Could not delete test project: {delete_response.status_code}")

        return True

    except requests.exceptions.ConnectionError:
        print("❌ Connection Error: Make sure the backend server is running on http://localhost:5000")
        return False
    except Exception as e:
        print(f"❌ Test Failed: {e}")
        return False

def test_health_check():
    """Test backend health check"""
    print("\n🏥 Testing Backend Health Check")
    print("=" * 40)

    try:
        response = requests.get(f'{BACKEND_URL}/api/health')
        if response.status_code == 200:
            print("✅ Backend is healthy")
            return True
        else:
            print(f"❌ Health check failed: {response.status_code}")
            return False
    except requests.exceptions.ConnectionError:
        print("❌ Cannot connect to backend server")
        return False

if __name__ == "__main__":
    print("🚀 Starting File Upload Tests")
    print("=" * 60)

    # Test backend health first
    health_ok = test_health_check()

    if not health_ok:
        print("\n❌ Backend server is not running. Please start the backend server first:")
        print("   cd backend && python app.py")
        exit(1)

    # Test file upload functionality
    upload_ok = test_file_upload()

    # Summary
    print("\n" + "=" * 60)
    print("📊 Test Summary:")
    print(f"   Backend Health: {'✅ PASS' if health_ok else '❌ FAIL'}")
    print(f"   File Upload: {'✅ PASS' if upload_ok else '❌ FAIL'}")

    if upload_ok:
        print("\n🎉 File upload functionality is working correctly!")
    else:
        print("\n⚠️  File upload test failed. Check the errors above.")
