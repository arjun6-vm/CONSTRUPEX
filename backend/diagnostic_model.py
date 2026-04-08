
from ultralytics import YOLO
import os

model_path = r'c:\costruprex\backend\trained_models\production_model.pt'
log_file = r'c:\costruprex\backend\diagnostic_results.txt'

with open(log_file, 'w') as f:
    if not os.path.exists(model_path):
        f.write(f"ERROR: Model not found at {model_path}\n")
        exit(1)

    try:
        model = YOLO(model_path)
        f.write(f"Model loaded: {model_path}\n")
        f.write(f"Classes: {model.names}\n")
        
        # Using a real image found in uploads
        test_image = r'c:\costruprex\backend\uploads\inference_08bec333-b5a3-411f-bf66-4375076a38d3.jpg'
        if os.path.exists(test_image):
            results = model.predict(test_image, conf=0.01)
            f.write(f"Inference run on {test_image}\n")
            for r in results:
                f.write(f"Found {len(r.boxes)} boxes on test image.\n")
                for box in r.boxes:
                    f.write(f"  Class: {model.names[int(box.cls.item())]}, Conf: {box.conf.item():.4f}\n")
        else:
            f.write(f"ERROR: Test image not found at {test_image}\n")

    except Exception as e:
        f.write(f"ERROR: {e}\n")
