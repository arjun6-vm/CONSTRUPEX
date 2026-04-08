
import os
import shutil
import sys
from ultralytics import YOLO

def swap_model(source_path, target_path=r'c:\costruprex\backend\trained_models\production_model.pt'):
    if not os.path.exists(source_path):
        print(f"❌ Error: Source model not found at {source_path}")
        return False
    
    # Create backup of current production model
    if os.path.exists(target_path):
        backup_path = target_path + ".bak"
        shutil.copy(target_path, backup_path)
        print(f"📦 Backed up current production model to {backup_path}")
    
    # Copy new model
    shutil.copy(source_path, target_path)
    print(f"✅ Swapped production model with {source_path}")
    
    # Verify with a quick test
    try:
        model = YOLO(target_path)
        print(f"🔍 Verified production model. Classes: {model.names}")
    except Exception as e:
        print(f"⚠️ Warning: Model loaded but failed verification: {e}")
    
    return True

if __name__ == "__main__":
    print("--- Construprex Model Reversion Utility ---")
    print("1. Revert to Calibration Run (best.pt)")
    print("2. Use Large Fine-Tune (best.pt)")
    print("3. Revert to base yolov8m.pt (COCO)")
    print("4. Custom source path")
    
    choice = input("Select an option (1-4): ") if len(sys.argv) < 2 else sys.argv[1]
    
    sources = {
        "1": r'c:\costruprex\backend\runs\calibration_run\weights\best.pt',
        "2": r'c:\costruprex\backend\trained_models\fine_tune\weights\best.pt',
        "3": r'c:\costruprex\backend\yolov8m.pt'
    }
    
    if choice in sources:
        swap_model(sources[choice])
    elif choice == "4" or os.path.exists(choice):
        path = input("Enter full path to model: ") if choice == "4" else choice
        swap_model(path)
    else:
        print("❌ Invalid choice.")
