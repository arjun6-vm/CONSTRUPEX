from ultralytics import YOLO
import os

def train():
    # 1. Load the model with current weights
    model_path = 'c:/costruprex/backend/trained_models/production_model.pt'
    model = YOLO(model_path)
    
    # 2. Dataset configuration
    data_yaml = 'c:/costruprex/backend/datasets/roboflow/master_dataset/data.yaml'
    
    import shutil
    if os.path.exists('c:/costruprex/backend/runs/calibration_run'):
        shutil.rmtree('c:/costruprex/backend/runs/calibration_run')

    # 3. Train for 5 epochs to settle the class remapping
    model.train(
        data=data_yaml,
        epochs=5,
        imgsz=640,
        batch=8, # conservative batch size
        device=0, # Use GPU
        amp=False, # Disable AMP for stability
        patience=0, # Disable early stopping
        name='calibration_run',
        project='c:/costruprex/backend/runs',
        exist_ok=True
    )
    
    # 4. Update the production model with results
    best_weights = 'c:/costruprex/backend/runs/calibration_run/weights/best.pt'
    if os.path.exists(best_weights):
        import shutil
        shutil.copy(best_weights, model_path)
        print(f"✅ CALIBRATION SUCCESSFUL. Production model updated.")
    else:
        print(f"❌ Best weights not found at {best_weights}")

if __name__ == "__main__":
    train()
