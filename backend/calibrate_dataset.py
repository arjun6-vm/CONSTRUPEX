from ultralytics import YOLO
import os
import yaml

def calibrate():
    # 1. Load Model Classes
    model_path = 'c:/costruprex/backend/trained_models/production_model.pt'
    model = YOLO(model_path)
    model_classes = model.names
    print(f"Model Classes: {model_classes}")

    # 2. Load Dataset Classes
    data_yaml_path = 'c:/costruprex/backend/datasets/roboflow/master_dataset/data.yaml'
    with open(data_yaml_path, 'r') as f:
        data_yaml = yaml.safe_load(f)
    dataset_classes = data_yaml['names']
    print(f"Dataset Classes: {dataset_classes}")

    # 3. Define Mapping (DATA_ID -> MODEL_ID)
    # Model: {0: 'Building', 1: 'Concrete Plantation', 2: 'Waterbody', 3: 'Roads/Pavement', 4: 'Empty Land'}
    # Data:  {0: 'building', 1: 'road', 2: 'waterbody', 3: 'vegetation', 4: 'barren_land'}
    
    # Mapping based on semantic similarity:
    mapping = {
        0: 0, # building -> Building
        1: 3, # road -> Roads/Pavement
        2: 2, # waterbody -> Waterbody
        3: 1, # vegetation -> Concrete Plantation (Assuming this is the closest match or needs calibration)
        4: 4  # barren_land -> Empty Land
    }
    
    print(f"Applying Mapping (Dataset ID -> Model ID): {mapping}")

    # 4. Remap Label Files
    base_dir = 'C:/costruprex/backend/datasets/roboflow/master_dataset'
    splits = ['train', 'valid', 'test']
    
    count = 0
    for split in splits:
        label_dir = os.path.join(base_dir, split, 'labels')
        if not os.path.exists(label_dir):
            continue
            
        print(f"Processing {split} split...")
        for label_file in os.listdir(label_dir):
            if not label_file.endswith('.txt'):
                continue
                
            path = os.path.join(label_dir, label_file)
            with open(path, 'r') as f:
                lines = f.readlines()
            
            new_lines = []
            modified = False
            for line in lines:
                parts = line.split()
                if not parts: continue
                
                old_id = int(parts[0])
                if old_id in mapping:
                    new_id = mapping[old_id]
                    if new_id != old_id:
                        parts[0] = str(new_id)
                        modified = True
                    new_lines.append(" ".join(parts) + "\n")
                else:
                    new_lines.append(line)
            
            if modified:
                with open(path, 'w') as f:
                    f.writelines(new_lines)
                count += 1

    print(f"Calibration Complete. Modified {count} label files.")

if __name__ == "__main__":
    calibrate()
