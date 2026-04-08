from ultralytics import YOLO
import os

def check():
    model = YOLO('c:/costruprex/backend/trained_models/production_model.pt')
    img_path = r'C:\costruprex\backend\datasets\roboflow\master_dataset\train\images\Empty-Land-Finder-(ELF)-1_jpg.rf.7f02d449339e10264403f1c8cdf434f5.jpg'
    label_path = r'C:\costruprex\backend\datasets\roboflow\master_dataset\train\labels\Empty-Land-Finder-(ELF)-1_jpg.rf.7f02d449339e10264403f1c8cdf434f5.txt'
    
    if not os.path.exists(img_path):
        print(f"Image not found: {img_path}")
        return
    
    # Run inference with very low confidence to see everything
    results = model.predict(img_path, conf=0.01)
    detected_count = len(results[0].boxes)
    
    # Read ground truth
    with open(label_path, 'r') as f:
        gt_lines = [l for l in f.readlines() if l.strip()]
    gt_count = len(gt_lines)
    
    print(f"\n--- ACCURACY TEST RESULT ---")
    print(f"Image: {os.path.basename(img_path)}")
    print(f"Ground Truth (Labels in dataset): {gt_count}")
    print(f"Model Detections (conf=0.01): {detected_count}")
    
    if gt_count > 0:
        recall = (detected_count / gt_count) * 100
        print(f"Recall@0.01: {recall:.2f}%")
    else:
        print("Image is background (0 labels).")

    if detected_count > 0:
        print("\nDetections:")
        for box in results[0].boxes:
            print(f"  Class: {model.names[int(box.cls)]}, Conf: {float(box.conf):.2f}")

if __name__ == "__main__":
    check()
