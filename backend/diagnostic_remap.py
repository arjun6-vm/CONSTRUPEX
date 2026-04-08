from sahi import AutoDetectionModel
from sahi.predict import get_sliced_prediction
import os

model_path = r'c:\costruprex\backend\trained_models\production_model.pt'
image_path = r'C:\costruprex\backend\uploads\inference_c3029f63-4467-4296-b455-96eb8a0158c2.jpg'

print(f"--- RE-MAPPING TEST (1=Building) ---")

detection_model = AutoDetectionModel.from_pretrained(
    model_type='yolov8',
    model_path=model_path,
    confidence_threshold=0.01,
    device='cpu'
)

result = get_sliced_prediction(image_path, detection_model, slice_height=1024, slice_width=1024)

# Force re-mapping for display
# Original Model thinks: 0=building, 1=road, 2=waterbody, 3=vegetation, 4=barren_land
# But we suspect: 1=building/vegetation?, 2=waterbody

counts = {}
for obj in result.object_prediction_list:
    cid = obj.category.id
    name = obj.category.name
    score = obj.score.value
    
    # Let's see everything found
    print(f"Found {name} (ID:{cid}) with score {score:.4f}")

print(f"--- END ---")
