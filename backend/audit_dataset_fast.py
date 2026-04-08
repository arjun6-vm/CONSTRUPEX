import os
from collections import Counter

dataset_path = r'c:\costruprex\backend\datasets\roboflow\master_dataset\train\labels'

print(f"Auditing Dataset: {dataset_path}")

if not os.path.exists(dataset_path):
    print("Dataset path not found.")
    exit(1)

count = 0
empty_files = 0
class_counts = Counter()

with os.scandir(dataset_path) as it:
    for entry in it:
        if entry.is_file() and entry.name.endswith('.txt'):
            count += 1
            if entry.stat().st_size == 0:
                empty_files += 1
                continue
            
            try:
                with open(entry.path, 'r') as f:
                    for line in f:
                        parts = line.split()
                        if parts:
                            class_counts[parts[0]] += 1
            except:
                pass
            
            if count % 1000 == 0:
                print(f"Processed {count} files...")

print(f"\nFinal Results:")
print(f"Total files: {count}")
print(f"Empty files: {empty_files}")
print(f"Class Distributions:")
for cid in sorted(class_counts.keys(), key=lambda x: int(x)):
    print(f" ID {cid}: {class_counts[cid]}")
