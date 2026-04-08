from sahi import AutoDetectionModel
from sahi.predict import get_sliced_prediction
import os

def test():
    MODEL_PATH = 'c:/costruprex/backend/trained_models/production_model.pt'
    target_image_path = r'c:\costruprex\backend\datasets\roboflow\master_dataset\train\images\Buildings-1_CBD_0013_1_0_jpg.rf.3c2f082e7c2079cb833daab5eea70c4f.jpg'
    
    if not os.path.exists(target_image_path):
        print(f"Image not found: {target_image_path}")
        return

    print("🚀 Running SAHI Test...")
    detection_model = AutoDetectionModel.from_pretrained(
        model_type='yolov8',
        model_path=MODEL_PATH,
        confidence_threshold=0.01, # Ultra low for testing
        device='cpu'
    )
    
    result = get_sliced_prediction(
        target_image_path,
        detection_model,
        slice_height=640,
        slice_width=640,
        overlap_height_ratio=0.2,
        overlap_width_ratio=0.2
    )
    
    print(f"Found {len(result.object_prediction_list)} objects.")
    for obj in result.object_prediction_list:
        print(f"  Class: {obj.category.name}, Score: {obj.score.value:.2f}")

if __name__ == "__main__":
    test()
