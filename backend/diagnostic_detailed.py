from sahi import AutoDetectionModel
from sahi.predict import get_sliced_prediction
import os
import json

model_path = r'c:\costruprex\backend\trained_models\production_model.pt' # This is the 311MB one now
image_path = r'C:\costruprex\backend\uploads\inference_c3029f63-4467-4296-b455-96eb8a0158c2.jpg'

if not os.path.exists(image_path):
    print(f"Error: {image_path} not found. Trying to find any inference_*.jpg")
    uploads = [f for f in os.listdir(r'c:\costruprex\backend\uploads') if f.startswith('inference_') and f.endswith('.jpg')]
    if uploads:
        image_path = os.path.join(r'c:\costruprex\backend\uploads', uploads[-1])
        print(f"Using: {image_path}")
    else:
        print("No images found.")
        exit(1)

print(f"--- DIAGNOSTIC START ---")
print(f"Model: {model_path}")
print(f"Image: {image_path}")

detection_model = AutoDetectionModel.from_pretrained(
    model_type='yolov8',
    model_path=model_path,
    confidence_threshold=0.01, # LOW threshold to see EVERYTHING
    device='cpu'
)

result = get_sliced_prediction(
    image_path,
    detection_model,
    slice_height=1024,
    slice_width=1024,
    overlap_height_ratio=0.2,
    overlap_width_ratio=0.2
)

detections = []
for obj in result.object_prediction_list:
    bbox = obj.bbox
    detections.append({
        'class': obj.category.name,
        'conf': float(obj.score.value),
        'bbox': [bbox.minx, bbox.miny, bbox.maxx, bbox.maxy]
    })

# Sort by confidence
detections.sort(key=lambda x: x['conf'], reverse=True)

print(f"Total detections found: {len(detections)}")
for i, d in enumerate(detections[:10]): # Show top 10
    print(f"{i+1}. {d['class']} ({d['conf']:.4f}) at {d['bbox']}")

if len(detections) > 10:
    print(f"... and {len(detections)-10} more.")

# Check for specific classes
classes = set(d['class'] for d in detections)
print(f"Unique classes detected: {classes}")

print(f"--- DIAGNOSTIC END ---")
