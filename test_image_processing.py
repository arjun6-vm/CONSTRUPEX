#!/usr/bin/env python3
"""
Test script for image processing and AI detection functionality
"""

import os
import requests
import json
from datetime import datetime

# Backend URL
BACKEND_URL = 'http://localhost:5000'

def test_image_processing():
    """Test image processing and AI detection functionality"""
    print("🖼️  Testing Image Processing and AI Detection")
    print("=" * 55)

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
            'name': 'Test Image Processing Project',
            'description': 'Project for testing image processing and AI detection',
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

        # Test image processing with mock Roboflow data
        print("\n🤖 Testing AI detection with mock Roboflow data...")

        # Mock Roboflow response data (without image data to use fallback)
        roboflow_data = {
            'predictions': [
                {
                    'x': 150,
                    'y': 200,
                    'width': 100,
                    'height': 80,
                    'confidence': 0.85,
                    'class': 'construction_crane'
                },
                {
                    'x': 300,
                    'y': 250,
                    'width': 120,
                    'height': 90,
                    'confidence': 0.92,
                    'class': 'building_foundation'
                },
                {
                    'x': 450,
                    'y': 180,
                    'width': 80,
                    'height': 60,
                    'confidence': 0.78,
                    'class': 'excavation_site'
                }
            ],
            'filename': 'test_satellite_image.jpg'
            # No image data provided - will use fallback to test.jpg
        }

        process_response = requests.post(
            f'{BACKEND_URL}/api/projects/{project_id}/process-images',
            json=roboflow_data,
            headers=headers
        )

        if process_response.status_code != 200:
            print(f"❌ Image processing failed: {process_response.status_code}")
            print(f"Response: {process_response.text}")
            return False

        process_result = process_response.json()
        result_id = process_result.get('result_id')
        results = process_result.get('results', {})

        print("✅ Image processing completed successfully")
        print(f"   Result ID: {result_id}")
        print(f"   Total images processed: {results.get('total_images', 0)}")
        print(f"   Total constructions detected: {results.get('summary', {}).get('total_constructions_detected', 0)}")
        print(f"   Potential illegal constructions: {results.get('summary', {}).get('potential_illegal_constructions', 0)}")

        # Test processed image retrieval
        print("\n🖼️  Testing processed image retrieval...")

        processed_images = results.get('processed_image_paths', [])
        if processed_images:
            image_filename = processed_images[0]
            image_response = requests.get(f'{BACKEND_URL}/api/projects/{project_id}/processed-image/{image_filename}')

            if image_response.status_code == 200:
                print(f"✅ Processed image retrieved successfully: {image_filename}")
                print(f"   Content-Type: {image_response.headers.get('Content-Type', 'Unknown')}")
                print(f"   Content-Length: {len(image_response.content)} bytes")
            else:
                print(f"⚠️  Processed image retrieval failed: {image_response.status_code}")
        else:
            print("⚠️  No processed images found")

        # Test project details to verify results are stored
        print("\n📊 Testing project details and stored results...")

        details_response = requests.get(f'{BACKEND_URL}/api/projects/{project_id}', headers=headers)
        if details_response.status_code == 200:
            project_details = details_response.json()
            result_count = project_details.get('result_count', 0)
            print(f"✅ Project details retrieved successfully")
            print(f"   Total results stored: {result_count}")

            if result_count > 0:
                print("✅ Detection results are properly stored in database")
            else:
                print("⚠️  No results found in project details")
        else:
            print(f"❌ Project details retrieval failed: {details_response.status_code}")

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
    print("🚀 Starting Image Processing Tests")
    print("=" * 60)

    # Test backend health first
    health_ok = test_health_check()

    if not health_ok:
        print("\n❌ Backend server is not running. Please start the backend server first:")
        print("   cd backend && python app.py")
        exit(1)

    # Test image processing functionality
    image_ok = test_image_processing()

    # Summary
    print("\n" + "=" * 60)
    print("📊 Test Summary:")
    print(f"   Backend Health: {'✅ PASS' if health_ok else '❌ FAIL'}")
    print(f"   Image Processing: {'✅ PASS' if image_ok else '❌ FAIL'}")

    if image_ok:
        print("\n🎉 Image processing and AI detection functionality is working correctly!")
    else:
        print("\n⚠️  Image processing test failed. Check the errors above.")
