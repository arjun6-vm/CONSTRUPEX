import requests

resp = requests.post(
    "http://localhost:5000/api/projects/90d6c3a8-81a1-4328-b0a7-bc5b2c7e1f18/change-detection",
    json={"image_filename_1": "fake1.jpg", "image_filename_2": "fake2.jpg"}
)

print(resp.status_code)
print(resp.text)
