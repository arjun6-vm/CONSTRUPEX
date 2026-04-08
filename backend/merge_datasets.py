import os
import shutil
import yaml

def merge_datasets():
    base_dir = os.path.dirname(os.path.abspath(__file__))
    roboflow_dir = os.path.join(base_dir, "datasets", "roboflow")
    
    # 1. Define the super-dataset location
    master_dir = os.path.join(roboflow_dir, "master_dataset")
    os.makedirs(master_dir, exist_ok=True)
    
    for split in ['train', 'valid', 'test']:
        os.makedirs(os.path.join(master_dir, split, 'images'), exist_ok=True)
        os.makedirs(os.path.join(master_dir, split, 'labels'), exist_ok=True)

    # 2. Define the classes we want in our Master Model
    # Order matters! This will dictate the class IDs (0=building, 1=road, etc.)
    master_classes = ['building', 'road', 'waterbody', 'vegetation', 'barren_land']
    
    # Define our source datasets and what classes they contain mapped to the master list
    # Format: Path to dataset folder -> { "Original Dataset Class Name" : "Master Class Name" }
    datasets_to_merge = {
        os.path.join(roboflow_dir, "Buildings-1"): {
            "construction": "building"  # The original dataset called it 'construction', we want 'building'
        },
        os.path.join(roboflow_dir, "roads", "Road-Detection-1"): {
            "road": "road"
        },
        os.path.join(roboflow_dir, "waterbodies", "Water_Bodies-1"): {
            "water": "waterbody"
        },
        os.path.join(roboflow_dir, "vegetation", "vegetation-3-6"): {
            "vegetation": "vegetation"
        },
        os.path.join(roboflow_dir, "barren_land", "Empty-Land-Finder-(ELF)-3"): {
            "LK": "barren_land"
        }
    }
    
    print("Starting dataset merge...")
    
    for ds_path, class_mapping in datasets_to_merge.items():
        if not os.path.exists(ds_path):
            print(f"Skipping {ds_path} (Not found)")
            continue
            
        print(f"\nProcessing {os.path.basename(ds_path)}...")
        
        # Read the source yaml to understand its class IDs
        yaml_path = os.path.join(ds_path, "data.yaml")
        if not os.path.exists(yaml_path): continue
        
        with open(yaml_path, 'r') as f:
            source_yaml = yaml.safe_load(f)
            
        source_names = source_yaml.get('names', [])
        
        for split in ['train', 'valid', 'test']:
            src_split_dir = os.path.join(ds_path, split)
            if not os.path.exists(src_split_dir): continue
            
            src_images_dir = os.path.join(src_split_dir, 'images')
            src_labels_dir = os.path.join(src_split_dir, 'labels')
            
            if not os.path.exists(src_images_dir) or not os.path.exists(src_labels_dir):
                continue
                
            images = os.listdir(src_images_dir)
            print(f"  Mergin {len(images)} images from {split} split...")
            
            for img_name in images:
                base_name = os.path.splitext(img_name)[0]
                lbl_name = base_name + ".txt"
                
                src_img_path = os.path.join(src_images_dir, img_name)
                src_lbl_path = os.path.join(src_labels_dir, lbl_name)
                
                # Make names globally unique to avoid collisions
                prefix = os.path.basename(ds_path) + "_"
                dst_img_name = prefix + img_name
                dst_lbl_name = prefix + lbl_name
                
                dst_img_path = os.path.join(master_dir, split, 'images', dst_img_name)
                dst_lbl_path = os.path.join(master_dir, split, 'labels', dst_lbl_name)
                
                # Copy image
                shutil.copy(src_img_path, dst_img_path)
                
                # Process and translate labels
                if os.path.exists(src_lbl_path):
                    with open(src_lbl_path, 'r') as f_in, open(dst_lbl_path, 'w') as f_out:
                        for line in f_in:
                            parts = line.strip().split()
                            if len(parts) >= 5:
                                original_class_id = int(parts[0])
                                
                                # Safety check: does the ID exist in the source YAML?
                                if original_class_id < len(source_names):
                                    original_class_name = source_names[original_class_id]
                                    
                                    # Translate to master class name
                                    if original_class_name in class_mapping:
                                        master_class_name = class_mapping[original_class_name]
                                        master_class_id = master_classes.index(master_class_name)
                                        
                                        # Write new translated line
                                        f_out.write(f"{master_class_id} {' '.join(parts[1:])}\n")

    # 3. Create the Master data.yaml
    master_yaml_path = os.path.join(master_dir, "data.yaml")
    with open(master_yaml_path, 'w') as f:
        f.write(f"path: {master_dir}\n")
        f.write(f"train: train/images\n")
        f.write(f"val: valid/images\n")
        f.write(f"test: test/images\n\n")
        f.write(f"nc: {len(master_classes)}\n")
        f.write("names:\n")
        for i, name in enumerate(master_classes):
             f.write(f"  {i}: {name}\n")
             
    print(f"\n✅ Master dataset created at: {master_yaml_path}")
                          
if __name__ == "__main__":
    merge_datasets()
