from ultralytics import YOLO
import os

# Use absolute paths
model_path = r'c:\costruprex\backend\trained_models\production_model.pt'
image_path = r'c:\costruprex\backend\uploads\inference_15f9b1f7-c395-48ba-a751-d62cf75153e1.jpg'

if not os.path.exists(image_path):
    print(f"Error: {image_path} not found.")
    exit(1)

print(f"Testing model: {model_path}")
print(f"Testing image: {image_path}")

model = YOLO(model_path)

thresholds = [0.001, 0.005, 0.01, 0.05, 0.1, 0.25]

for conf in thresholds:
    results = model.predict(image_path, conf=conf, save=False, verbose=False)
    counts = {}
    for r in results:
        for box in r.boxes:
            cls = int(box.cls[0])
            name = model.names[cls]
            counts[name] = counts.get(name, 0) + 1
    
    print(f"Conf {conf}: {counts}")
