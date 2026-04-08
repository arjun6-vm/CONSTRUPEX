import os
from collections import Counter

d = r'C:\costruprex\backend\datasets\roboflow\master_dataset\train\labels'
if not os.path.exists(d):
    print(f"Error: {d} not found.")
    exit(1)

non_empty_prefixes = Counter()
for f in os.listdir(d):
    if not f.endswith('.txt'): continue
    if os.path.getsize(os.path.join(d, f)) > 0:
        prefix = f.split('-')[0] if '-' in f else 'Other'
        non_empty_prefixes[prefix] += 1

print("--- NON-EMPTY PREFIXES ---")
print(dict(non_empty_prefixes))
print("--- END ---")
