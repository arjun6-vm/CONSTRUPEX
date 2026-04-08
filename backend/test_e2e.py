import requests
import json

base_url = "http://localhost:5000/api"

def e2e_test():
    # 1. Register/Login
    print("Logging in...")
    try:
        res = requests.post(f"{base_url}/auth/register", json={"username": "e2etester", "email": "e2e@tester.com", "password": "password"})
    except: pass
    res = requests.post(f"{base_url}/auth/login", json={"username": "e2etester", "password": "password"})
    token = res.json()['token']
    headers = {"Authorization": f"Bearer {token}"}
    
    # 2. Create Project
    print("Creating project...")
    res = requests.post(f"{base_url}/projects", headers=headers, json={
        "name": "Change Detection Test",
        "description": "testing",
        "latitude": 37.0,
        "longitude": -122.0
    })
    proj_id = res.json()['project']['id']
    
    # 3. Upload exactly 2 files
    print("Uploading files...")
    import cv2
    import numpy as np
    import os
    os.makedirs('tmp_upload', exist_ok=True)
    img1 = np.ones((100, 100, 3), dtype=np.uint8) * 200
    img2 = np.ones((100, 100, 3), dtype=np.uint8) * 200
    cv2.rectangle(img2, (10,10), (50,50), (0,0,255), -1)
    cv2.imwrite('tmp_upload/file1.jpg', img1)
    cv2.imwrite('tmp_upload/file2.jpg', img2)
    
    with open('tmp_upload/file1.jpg', 'rb') as f1:
        res = requests.post(f"{base_url}/projects/{proj_id}/upload", headers=headers, files={'file': ('file1.jpg', f1, 'image/jpeg')}, data={'file_type': 'image'})
    with open('tmp_upload/file2.jpg', 'rb') as f2:
        res = requests.post(f"{base_url}/projects/{proj_id}/upload", headers=headers, files={'file': ('file2.jpg', f2, 'image/jpeg')}, data={'file_type': 'image'})
        
    print("Files uploaded!")
    
    # 4. Run change detection
    print("Running Change Detection...")
    payload = {
        "image_filename_1": "file1.jpg",
        "image_filename_2": "file2.jpg"
    }
    res = requests.post(f"{base_url}/projects/{proj_id}/change-detection", headers=headers, json=payload)
    print("Change Detection Response:", res.status_code, res.text)
    
if __name__ == "__main__":
    e2e_test()
