
import os
import threading
import time
from datetime import datetime

class TrainingService:
    """
    Manages background model fine-tuning jobs based on user-verified data.
    """
    
    def __init__(self, dataset_manager):
        self.dataset_manager = dataset_manager
        self.is_training = False
        self.last_training_at = None
        self.min_samples_required = 10 # For demo; usually 100+
        
    def check_and_train(self):
        """
        Checks if enough data exists and starts training thread.
        Returns: status dict
        """
        if self.is_training:
            return {'status': 'running', 'message': 'Training already in progress'}
            
        # Check if we have the massive Roboflow dataset
        master_dataset_path = os.path.join(os.path.dirname(__file__), 'datasets', 'roboflow', 'master_dataset', 'data.yaml')
        has_roboflow = os.path.exists(master_dataset_path)

        # Count samples
        confirmed_count = self._count_samples()
        
        if confirmed_count < self.min_samples_required and not has_roboflow:
            return {
                'status': 'skipped', 
                'message': f'Not enough samples. Have {confirmed_count}, need {self.min_samples_required}.',
                'count': confirmed_count
            }
            
        # Start training thread
        thread = threading.Thread(target=self._run_training_stub)
        thread.daemon = True
        thread.start()
        
        return {'status': 'started', 'message': 'Training job initiated in background.'}

    def _count_samples(self):
        """Count confirmed images in dataset manager"""
        try:
            return len([f for f in os.listdir(self.dataset_manager.images_dir) if f.endswith(('.jpg', '.png'))])
        except:
            return 0

    def _run_training_stub(self):
        """
        Executes actual YOLOv8 training process.
        """
        self.is_training = True
        try:
            from ultralytics import YOLO
            
            print("🚀 STARTING REAL MODEL FINE-TUNING...")
            
            # 1. Prepare Data
            master_dataset_path = os.path.join(os.path.dirname(__file__), 'datasets', 'roboflow', 'master_dataset', 'data.yaml')
            if os.path.exists(master_dataset_path):
                print("Step 1/3: Using Massive Roboflow External Master Dataset (Multi-Class)...")
                yaml_path = master_dataset_path
            else:
                print("Step 1/3: Preparing User Verification Dataset...")
                yaml_path = self.dataset_manager.export_to_yolo()
            
            # 2. Load Model
            # Start from the current production model if it exists, otherwise use base medium model.
            # This ensures that local training stacks on top of the Kaggle weights.
            production_model = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'trained_models', 'production_model.pt')
            
            if os.path.exists(production_model):
                print(f"Step 2/3: Model Initialization (Fine-tuning from {production_model})...")
                model = YOLO(production_model)
            else:
                print("Step 2/3: Model Initialization (Using base yolov8m.pt)...")
                model = YOLO('yolov8m.pt') 
            
            # 3. Train
            print("Step 3/3: Executing PyTorch Training...")
            results = model.train(
                data=yaml_path, 
                epochs=10,             # Decreased to 10 for faster training
                imgsz=640, 
                batch=8,               # Lowered to 8 to fit in 4GB VRAM (prevents OOM crashes)
                device=0,              # Force use of NVIDIA RTX GPU
                workers=0,             # Set to 0 for Windows stability (prevents worker stalls)
                project='trained_models', 
                name='fine_tune', 
                exist_ok=True,         # Overwrite 'fine_tune' dir for simplicity
                optimizer='auto',      # Uses best optimizer (AdamW usually)
                plots=False,           # Disable plotting to prevent background crashes
                fliplr=0.5,            # Data Augmentation: Horizontal flip
                flipud=0.5,            # Data Augmentation: Vertical flip
                hsv_h=0.015,           # Data Augmentation: Color hue shift
                hsv_s=0.7,             # Data Augmentation: Color saturation shift
                hsv_v=0.4,             # Data Augmentation: Color value/brightness shift
                degrees=10.0,          # Data Augmentation: Slight rotation
                translate=0.1,         # Data Augmentation: Slight translation
                scale=0.5,             # Data Augmentation: Scaling to simulate zoom
                mosaic=1.0             # Mosaic augmentation (excellent for small objects)
            )
            
            # Save final best model to a known location
            best_model_path = os.path.join('trained_models', 'fine_tune', 'weights', 'best.pt')
            destination = os.path.join('trained_models', 'production_model.pt')
            
            import shutil
            if os.path.exists(best_model_path):
                # Backup old production model before overwriting
                if os.path.exists(destination):
                    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                    backup_name = f"production_model_pre_{timestamp}.pt"
                    shutil.copy(destination, os.path.join(os.path.dirname(destination), backup_name))
                    print(f"📦 Backed up previous model to {backup_name}")
                
                shutil.copy(best_model_path, destination)
                print(f"✅ MODEL FINE-TUNING COMPLETE. New weights saved to '{destination}'")
            else:
                print("⚠️ Training finished but 'best.pt' not found.")
                
            self.last_training_at = datetime.utcnow().isoformat()
            
        except ImportError:
            print("❌ 'ultralytics' library not found. Please pip install ultralytics.")
        except Exception as e:
            print(f"❌ Training Failed: {e}")
        finally:
            self.is_training = False

# Will be initialized in app.py with the dataset_manager instance
