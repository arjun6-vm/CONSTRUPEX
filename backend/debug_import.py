try:
    import torch
    print(f"Torch version: {torch.__version__}")
    print(f"CUDA available: {torch.cuda.is_available()}")
    
    from ultralytics import YOLO
    print("Successfully imported YOLO from ultralytics")
    
except ImportError as e:
    print(f"Caught ImportError: {e}")
    import traceback
    traceback.print_exc()
except Exception as e:
    print(f"Caught Exception: {e}")
    import traceback
    traceback.print_exc()
