from sahi import AutoDetectionModel
from sahi.predict import get_sliced_prediction
import os

model_path = r'c:\costruprex\backend\runs\calibration_run\weights\best.pt'
image_path = r'C:\costruprex\backend\uploads\inference_c3029f63-4467-4296-b455-96eb8a0158c2.jpg'

if not os.path.exists(image_path):
    uploads = [f for f in os.listdir(r'c:\costruprex\backend\uploads') if f.startswith('inference_') and f.endswith('.jpg')]
    if uploads: image_path = os.path.join(r'c:\costruprex\backend\uploads', uploads[-1])
    else: exit(1)

print(f"--- CALIBRATION MODEL TEST ---")
print(f"Model: {model_path}")
print(f"Image: {image_path}")

try:
    detection_model = AutoDetectionModel.from_pretrained(
        model_type='yolov8',
        model_path=model_path,
        confidence_threshold=0.01,
        device='cpu'
    )

    result = get_sliced_prediction(
        image_path,
        detection_model,
        slice_height=1024,
        slice_width=1024
    )

    counts = {}
    for obj in result.object_prediction_list:
        name = obj.category.name
        counts[name] = counts.get(name, 0) + 1
        if counts[name] < 5:
             print(f"Detected {name} ({obj.score.value:.4f}) at {obj.bbox}")

    print(f"Final counts: {counts}")
except Exception as e:
    print(f"ERROR: {e}")

print(f"--- END ---")
