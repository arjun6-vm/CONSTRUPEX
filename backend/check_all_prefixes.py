import os
from collections import Counter

d = r'C:\costruprex\backend\datasets\roboflow\master_dataset\train\labels'
if not os.path.exists(d):
    print(f"Error: {d} not found.")
    exit(1)

results = Counter()
for f in os.listdir(d):
    if not f.endswith('.txt'): continue
    if os.path.getsize(os.path.join(d, f)) > 0:
        p = f.split('-')[0] if '-' in f else 'Other'
        results[p] += 1

print("!!!NON-EMPTY PREFIXES!!!")
for k, v in sorted(results.items()):
    print(f"{k}: {v}")
print("--- END ---")
