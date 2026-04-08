from sahi import AutoDetectionModel
from sahi.predict import get_sliced_prediction
import os

# TEST THE 311MB MODEL
model_path = r'c:\costruprex\backend\trained_models\fine_tune\weights\best.pt'
image_path = r'c:\costruprex\backend\uploads\inference_15f9b1f7-c395-48ba-a751-d62cf75153e1.jpg'

if not os.path.exists(model_path):
    print(f"Error: Model {model_path} not found.")
    exit(1)
if not os.path.exists(image_path):
    print(f"Error: Image {image_path} not found.")
    exit(1)

print(f"Loading LARGE model: {model_path}")
detection_model = AutoDetectionModel.from_pretrained(
    model_type='yolov8',
    model_path=model_path,
    confidence_threshold=0.01, # Testing at 0.01 first
    device='cpu'
)

print(f"Running SAHI on: {image_path}")
result = get_sliced_prediction(
    image_path,
    detection_model,
    slice_height=1024,
    slice_width=1024,
    overlap_height_ratio=0.2,
    overlap_width_ratio=0.2
)

counts = {}
for obj in result.object_prediction_list:
    name = obj.category.name
    score = obj.score.value
    counts[name] = counts.get(name, 0) + 1
    # print(f"Detected {name}: score={score:.4f}")

print(f"\nFinal Counts (311MB Model @ 0.01): {counts}")
