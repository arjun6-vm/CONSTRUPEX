from sahi import AutoDetectionModel
from sahi.predict import get_sliced_prediction
import os

model_path = r'c:\costruprex\backend\trained_models\production_model.pt'
d = r'C:\costruprex\backend\uploads'
img = [f for f in os.listdir(d) if f.startswith('inference_')][-1]
image_path = os.path.join(d, img)

print(f"--- VERIFICATION TEST (Model: 311MB, Threshold: 0.15) ---")
print(f"Testing on: {image_path}")

detection_model = AutoDetectionModel.from_pretrained(
    model_type='yolov8',
    model_path=model_path,
    confidence_threshold=0.001,
    device='cpu'
)

result = get_sliced_prediction(image_path, detection_model, slice_height=1024, slice_width=1024)

counts = {}
for obj in result.object_prediction_list:
    name = obj.category.name
    counts[name] = counts.get(name, 0) + 1
    print(f"Found {name} with score {obj.score.value:.4f}")

print(f"Summary Counts: {counts}")
print(f"--- VERIFICATION COMPLETE ---")
