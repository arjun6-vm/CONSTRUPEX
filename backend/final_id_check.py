import os
from collections import Counter

d = r'C:\costruprex\backend\datasets\roboflow\master_dataset\train\labels'
if not os.path.exists(d):
    print(f"Error: {d} not found.")
    exit(1)

results = {}
for f in os.listdir(d):
    if not f.endswith('.txt'): continue
    if os.path.getsize(os.path.join(d, f)) > 0:
        prefix = f.split('-')[0] if '-' in f else 'Other'
        if prefix not in results:
            results[prefix] = Counter()
        
        with open(os.path.join(d, f), 'r') as f_in:
            for line in f_in:
                results[prefix][line.split()[0]] += 1

print("!!!FINAL ID MAPPING!!!")
for p, counts in sorted(results.items()):
    print(f"{p}: {dict(counts)}")
print("--- END ---")
