import os
from collections import Counter

d = r'C:\costruprex\backend\datasets\roboflow\master_dataset\train\labels'
if not os.path.exists(d):
    print(f"Error: {d} not found.")
    exit(1)

files = [f for f in os.listdir(d) if f.endswith('.txt')]
prefixes = Counter()
mapping = {}

for f in files:
    prefix = f.split('-')[0] if '-' in f else 'Other'
    prefixes[prefix] += 1
    
    p_path = os.path.join(d, f)
    if os.path.getsize(p_path) > 0:
        if prefix not in mapping:
            mapping[prefix] = Counter()
        with open(p_path, 'r') as f_in:
            for line in f_in:
                parts = line.split()
                if parts:
                    mapping[prefix][parts[0]] += 1

print("--- DATASET SUMMARY ---")
print(f"Total files: {len(files)}")
print(f"Prefixes found: {dict(prefixes)}")
print("\nMapping (Prefix -> {ClassID: Count}):")
for p, counts in mapping.items():
    print(f"{p}: {dict(counts)}")
print("--- END ---")
