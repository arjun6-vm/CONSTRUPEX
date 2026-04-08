import requests

base_url = "http://localhost:5000/api"

def test_routes():
    # Login
    res = requests.post(f"{base_url}/auth/login", json={"username": "testuser", "password": "password123"})
    if res.status_code != 200:
        print("Login failed:", res.text)
        return
    token = res.json()['token']
    headers = {"Authorization": f"Bearer {token}"}
    
    # Get projects
    res = requests.get(f"{base_url}/projects", headers=headers)
    projects = res.json()
    if not projects:
        print("No projects")
        return
        
    p = projects[0]
    res = requests.get(f"{base_url}/projects/{p['id']}", headers=headers)
    proj_details = res.json()
    results = proj_details.get('results', [])
    if not results:
        print("No results")
        return
        
    # Find a KML file
    kml_files = [f for f in p.get('files', []) if f['file_type'] == 'kml']
    if kml_files:
        print(f"Testing KML predict for file {kml_files[0]['id']}...")
        url = f"{base_url}/projects/{p['id']}/kml/{kml_files[0]['id']}/predict"
        ans = requests.post(url, headers=headers)
        print("KML Predict:", ans.status_code, ans.text[:500])
        
    # Find images
    img_files = [f for f in p.get('files', []) if f['file_type'] == 'image']
    if len(img_files) >= 2:
        print(f"Testing Change Detection...")
        url = f"{base_url}/projects/{p['id']}/change-detection"
        payload = {"image_filename_1": img_files[0]['filename'], "image_filename_2": img_files[1]['filename']}
        ans = requests.post(url, headers=headers, json=payload)
        print("Change Det:", ans.status_code, ans.text[:500])
    
if __name__ == "__main__":
    test_routes()
