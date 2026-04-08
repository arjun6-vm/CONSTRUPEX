import cv2
import numpy as np
import json

img = np.zeros((10,10), dtype=np.uint8)
cv2.rectangle(img, (1,1), (5,5), 255, -1)
contours, _ = cv2.findContours(img, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
area = cv2.contourArea(contours[0])
print("Type of area:", type(area))
try:
    json.dumps({'area': area})
    print("Serialization OK")
except Exception as e:
    print("Serialization Error:", e)

# Test change_score
score = (area / 100) * 100
print("Type of score:", type(score))
