import requests
import uuid

# Write a dummy image to test
import cv2
import numpy as np
import os

os.makedirs('uploads/test_proj', exist_ok=True)
img1 = np.ones((100, 100, 3), dtype=np.uint8) * 255
img2 = np.ones((100, 100, 3), dtype=np.uint8) * 255
cv2.rectangle(img2, (10,10), (50,50), (0,0,255), -1)

cv2.imwrite('uploads/test_proj/img1.jpg', img1)
cv2.imwrite('uploads/test_proj/img2.jpg', img2)

# from backend code
from change_detection import ChangeDetector
cd = ChangeDetector('processed_images')
res = cd.detect_changes('uploads/test_proj/img1.jpg', 'uploads/test_proj/img2.jpg')

print("CD Result:", res)
