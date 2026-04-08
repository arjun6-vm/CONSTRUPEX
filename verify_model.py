from ultralytics import YOLO
import os
import glob

def main():
    model = YOLO(r'C:\costruprex\backend\trained_models\production_model.pt')
    images = glob.glob(r'C:\costruprex\backend\datasets\roboflow\master_dataset\train\images\*.jpg')[:10]
    
    print(f"Testing model on {len(images)} images with conf=0.01...")
    total_detections = 0
    for img in images:
        results = model.predict(img, conf=0.01, imgsz=1024, verbose=False)
        for box in results[0].boxes:
            cls_id = int(box.cls)
            cls_name = model.names[cls_id]
            total_detections += 1
            print(f"  Detected: {cls_name} (conf={float(box.conf):.2f})")
    
    print(f"\nTotal detections: {total_detections}")
    if total_detections > 0:
        print("✅ Model is producing detections locally.")
    else:
        print("❌ Model produced ZERO detections across 10 sample images at conf=0.01.")

if __name__ == "__main__":
    main()
