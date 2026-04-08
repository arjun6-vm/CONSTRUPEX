import os

def check_labels():
    dataset_dir = 'c:/costruprex/backend/datasets/roboflow/master_dataset'
    splits = ['train', 'valid', 'test']
    
    invalid_count = 0
    total_files = 0
    
    for split in splits:
        label_dir = os.path.join(dataset_dir, split, 'labels')
        if not os.path.exists(label_dir):
            continue
            
        print(f"Checking {split} split...")
        for f in os.listdir(label_dir):
            if not f.endswith('.txt'):
                continue
            
            total_files += 1
            path = os.path.join(label_dir, f)
            with open(path, 'r') as file:
                lines = file.readlines()
            
            for line in lines:
                parts = line.split()
                if not parts:
                    continue
                
                try:
                    cls_id = int(parts[0])
                    if cls_id >= 5:
                        print(f"❌ INVALID ID {cls_id} in {split}/{f}")
                        invalid_count += 1
                except ValueError:
                    print(f"❌ CORRUPT LINE in {split}/{f}: {line.strip()}")
                    invalid_count += 1

    print(f"\nAudit complete. Checked {total_files} files.")
    print(f"Found {invalid_count} total invalid labels.")

if __name__ == "__main__":
    check_labels()
