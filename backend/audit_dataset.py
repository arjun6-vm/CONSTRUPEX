import os
from collections import Counter

dataset_path = r'c:\costruprex\backend\datasets\roboflow\master_dataset\train\labels'

print(f"Auditing Dataset: {dataset_path}")

if not os.path.exists(dataset_path):
    print("Dataset path not found.")
    exit(1)

files = [f for f in os.listdir(dataset_path) if f.endswith('.txt')]
print(f"Total label files: {len(files)}")

class_counts = Counter()
empty_files = 0

for i, f in enumerate(files):
    path = os.path.join(dataset_path, f)
    if os.path.getsize(path) == 0:
        empty_files += 1
        continue
    
    with open(path, 'r') as file:
        lines = file.readlines()
        for line in lines:
            parts = line.split()
            if parts:
                class_id = parts[0]
                class_counts[class_id] += 1

print(f"Empty files: {empty_files}")
print(f"Class Distributions (ID: Count):")
for cid in sorted(class_counts.keys(), key=lambda x: int(x)):
    print(f"ID {cid}: {class_counts[cid]}")

# Mapping from data.yaml: ['building', 'road', 'waterbody', 'vegetation', 'barren_land']
mapping = ['building', 'road', 'waterbody', 'vegetation', 'barren_land']
print("\nExpected Mapping (from data.yaml):")
for i, name in enumerate(mapping):
    print(f"ID {i}: {name}")

print("\nSample filenames for non-empty files:")
non_empty = [f for f in files if os.path.getsize(os.path.join(dataset_path, f)) > 0]
for f in non_empty[:10]:
    print(f" - {f}")
