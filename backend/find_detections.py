from ultralytics import YOLO
import os

def find():
    model = YOLO('c:/costruprex/backend/trained_models/production_model.pt')
    img_dir = 'c:/costruprex/backend/datasets/roboflow/master_dataset/train/images'
    
    imgs = [os.path.join(img_dir, f) for f in os.listdir(img_dir) if f.endswith('.jpg')]
    print(f"Total images found: {len(imgs)}")
    
    count = 0
    max_test = 500
    found_any = False
    
    for i in range(min(max_test, len(imgs))):
        img = imgs[i]
        results = model.predict(img, conf=0.01, verbose=False)
        if len(results[0].boxes) > 0:
            print(f"POSITIVE: {os.path.basename(img)} detected {len(results[0].boxes)} objects.")
            found_any = True
            # Print details of the first positive
            for box in results[0].boxes:
                print(f"  Class: {model.names[int(box.cls)]}, Conf: {float(box.conf):.2f}")
            break
        
        if (i+1) % 100 == 0:
            print(f"Checked {i+1} images...")

    if not found_any:
        print(f"Checked {min(max_test, len(imgs))} images and found 0 detections even at conf=0.01.")
        print("This suggests the production_model.pt weights may be mismatched with the current dataset's perspective or classes.")

if __name__ == "__main__":
    find()
