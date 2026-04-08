
from ultralytics import YOLO
import os

model_path = r'c:\costruprex\backend\runs\calibration_run\weights\best.pt'
log_file = r'c:\costruprex\backend\diagnostic_results_cal.txt'

with open(log_file, 'w') as f:
    if not os.path.exists(model_path):
        f.write(f"ERROR: Model not found at {model_path}\n")
        exit(1)

    try:
        model = YOLO(model_path)
        f.write(f"Model loaded: {model_path}\n")
        f.write(f"Classes: {model.names}\n")
    except Exception as e:
        f.write(f"ERROR: {e}\n")
