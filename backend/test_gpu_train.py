import torch
from ultralytics import YOLO
import os

def test_minimal_train():
    print(f"CUDA available: {torch.cuda.is_available()}")
    if not torch.cuda.is_available():
        print("Error: CUDA not available. Cannot test GPU training.")
        return

    print(f"Device Name: {torch.cuda.get_device_name(0)}")
    
    # Minimal YAML content
    ds_path = os.path.join(os.getcwd(), 'datasets', 'roboflow', 'master_dataset')
    yaml_content = f"""
path: {ds_path}
train: train/images
val: valid/images
nc: 5
names:
  0: building
  1: road
  2: waterbody
  3: vegetation
  4: barren_land
"""
    with open('min_test.yaml', 'w') as f:
        f.write(yaml_content)

    print("Loading model...")
    model = YOLO('yolov8n.pt') # Smaller model for testing
    
    print("Starting minimal training (1 epoch, 1 image batch)...")
    try:
        model.train(
            data='min_test.yaml',
            epochs=1,
            imgsz=640,
            device=0, # Force GPU
            batch=1,
            plots=False # Skip plotting to avoid potential matplotlib issues
        )
        print("✅ Minimal training successful on GPU!")
    except Exception as e:
        print(f"❌ Training failed: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_minimal_train()
