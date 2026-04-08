import os
from collections import Counter

d = r'C:\costruprex\backend\datasets\roboflow\master_dataset\train\labels'
if not os.path.exists(d):
    print(f"Error: {d} not found.")
    exit(1)

files = [f for f in os.listdir(d) if f.endswith('.txt')]
results = {}

for f in files:
    prefix = f.split('-')[0] if '-' in f else 'Other'
    if 'Build' in prefix or 'Veg' in prefix:
        if prefix not in results:
            results[prefix] = Counter()
        
        p_path = os.path.join(d, f)
        if os.path.getsize(p_path) > 0:
            with open(p_path, 'r') as f_in:
                for line in f_in:
                    parts = line.split()
                    if parts:
                        results[prefix][parts[0]] += 1
        else:
            # Keep track of empty files for these prefixes
            results[prefix]['EMPTY_FILES'] += 1

print("--- DETAILED TARGETED AUDIT ---")
for p, counts in results.items():
    print(f"{p}: {dict(counts)}")
print("--- END ---")
