import requests

base_url = "http://localhost:5000/api"

def test_routes():
    # Attempt to hit the feedback route with a dummy token or no token
    # to see if it responds with 401 Unauthorized or 404 Not Found
    # If 404, it means the URL pattern is failing to match.
    
    url = f"{base_url}/projects/123-abc/results/456-def/feedback"
    print(f"Testing {url}")
    res = requests.post(url, json={"item_index": 0, "status": "confirmed"})
    print(res.status_code, res.text)
    
if __name__ == "__main__":
    test_routes()
