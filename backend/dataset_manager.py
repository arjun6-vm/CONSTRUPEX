
import os
import cv2
import uuid
import json
import shutil
import random
from datetime import datetime

class DatasetManager:
    """
    Manages the collection of user-verified samples for Weekly Supervised Learning.
    Saves image patches and YOLO-format labels.
    """
    
    def __init__(self, base_dir="datasets/user_verified"):
        # Make path absolute relative to this file
        if not os.path.isabs(base_dir):
            base_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), base_dir)
            
        self.base_dir = base_dir
        self.images_dir = os.path.join(base_dir, "images")
        self.labels_dir = os.path.join(base_dir, "labels")
        
        os.makedirs(self.images_dir, exist_ok=True)
        os.makedirs(self.labels_dir, exist_ok=True)
        
    def save_verified_sample(self, source_image_path, bbox, class_name, user_status):
        """
        Saves a verified sample.
        args:
            source_image_path: Absolute path to the original full satellite image
            bbox: [x, y, width, height] (center_x, center_y, w, h) or [x1, y1, x2, y2]
                  Assuming standard Roboflow/YOLO output which is often [x, y, width, height] (center) 
                  BUT app.py drawing logic suggests: x1 = x - width/2. So bbox is [center_x, center_y, width, height].
            class_name: The verified class (e.g. 'building')
            user_status: 'confirmed' or 'rejected'
        """
        
        if user_status != 'confirmed':
            # For now, we only train on positives. 
            # Future: use 'rejected' for hard negative mining.
            return None

        if not os.path.exists(source_image_path):
            print(f"Error: Source image not found at {source_image_path}")
            return None
            
        try:
            # Read image
            img = cv2.imread(source_image_path)
            if img is None:
                return None
                
            img_h, img_w = img.shape[:2]
            
            # Unpack bbox (assuming [center_x, center_y, width, height] from app.py logic)
            cx, cy, w, h = bbox
            
            # Convert to top-left corners for cropping
            x1 = int(cx - w/2)
            y1 = int(cy - h/2)
            x2 = int(cx + w/2)
            y2 = int(cy + h/2)
            
            # Clip to image bounds
            x1 = max(0, x1)
            y1 = max(0, y1)
            x2 = min(img_w, x2)
            y2 = min(img_h, y2)
            
            # Crop
            patch = img[y1:y2, x1:x2]
            
            if patch.size == 0:
                return None
                
            # Generate unique ID
            sample_id = str(uuid.uuid4())
            filename = f"{class_name}_{sample_id}.jpg"
            save_path = os.path.join(self.images_dir, filename)
            
            # Save Image Patch
            cv2.imwrite(save_path, patch)
            
            # Save Label (YOLO format for this patch would be "0 0.5 0.5 1 1" since it's the whole patch)
            # OR we verify the presence of the object in the patch.
            # Actually, standard practice for "classification" of patches: just put in class folder.
            # But if we want to retrain YOLO detection, we strictly need the object relative to the IMAGE.
            # UPGRADE STRATEGY: We are "fine-tuning". 
            # If we train on crops, we are training a Classifier, not a Detector.
            # If we train a detector, we need the FULL image + Label file.
            
            # Let's save the PATCH for "Classification/Verification" checks (easier)
            # AND save a metadata file linking to the original image for "Detection" retraining.
            
            metadata = {
                "source_image": source_image_path,
                "bbox_original": bbox,
                "class_name": class_name,
                "added_at": datetime.utcnow().isoformat()
            }
            
            with open(os.path.join(self.labels_dir, f"{sample_id}.json"), 'w') as f:
                json.dump(metadata, f)
                
            print(f"Saved verified sample: {save_path}")
            return save_path
            
        except Exception as e:
            print(f"Error saving sample: {str(e)}")
            return None

    def export_to_yolo(self):
        """
        Exports the verified images and metadata into a PyTorch/YOLO
        compatible dataset structure (images/train, labels/train, data.yaml)
        Returns the path to the data.yaml file.
        """
        # Define output directory
        export_dir = os.path.join(self.base_dir, "yolo_export")
        os.makedirs(export_dir, exist_ok=True)
        
        # Create YOLO structure
        for subset in ['train', 'val']:
            os.makedirs(os.path.join(export_dir, 'images', subset), exist_ok=True)
            os.makedirs(os.path.join(export_dir, 'labels', subset), exist_ok=True)

        # Collect all metadata files
        metadata_files = [f for f in os.listdir(self.labels_dir) if f.endswith('.json')]
        
        # For simplicity, assign all classes to ID 0 ('construction')
        # If there are multiple classes, this needs a proper mapping
        classes_map = {'construction': 0}
        
        # Simple train/val split (80/20)
        random.shuffle(metadata_files)
        split_idx = int(0.8 * len(metadata_files))
        
        def process_subset(subset_files, subset_name):
            for m_file in subset_files:
                with open(os.path.join(self.labels_dir, m_file), 'r') as f:
                    data = json.load(f)
                
                source_image = data.get('source_image')
                if not source_image or not os.path.exists(source_image):
                    continue
                    
                # The bbox is [center_x, center_y, width, height] in pixel coordinates
                # YOLO needs normalized coordinates: [x_center, y_center, width, height] (all 0-1)
                img = cv2.imread(source_image)
                if img is None: continue
                img_h, img_w = img.shape[:2]
                
                cx, cy, w, h = data['bbox_original']
                
                norm_cx = cx / img_w
                norm_cy = cy / img_h
                norm_w = w / img_w
                norm_h = h / img_h
                
                class_id = classes_map.get(data.get('class_name', 'construction'), 0)
                yolo_label_str = f"{class_id} {norm_cx} {norm_cy} {norm_w} {norm_h}"
                
                base_name = os.path.splitext(os.path.basename(source_image))[0]
                new_image_name = f"{base_name}_{uuid.uuid4().hex[:6]}.jpg"
                new_label_name = f"{os.path.splitext(new_image_name)[0]}.txt"
                
                # Copy image
                shutil.copy(
                    source_image, 
                    os.path.join(export_dir, 'images', subset_name, new_image_name)
                )
                
                # Write label
                with open(os.path.join(export_dir, 'labels', subset_name, new_label_name), 'w') as f:
                    f.write(yolo_label_str)

        process_subset(metadata_files[:split_idx], 'train')
        process_subset(metadata_files[split_idx:], 'val')
        
        # Write data.yaml
        yaml_path = os.path.join(export_dir, 'data.yaml')
        with open(yaml_path, 'w') as f:
            f.write(f"path: {export_dir}\n")
            f.write(f"train: images/train\n")
            f.write(f"val: images/val\n\n")
            f.write("names:\n")
            f.write("  0: construction\n")
            
        return yaml_path

# Global instance
dataset_manager = DatasetManager()
