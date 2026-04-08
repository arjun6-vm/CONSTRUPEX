import os
from collections import Counter

d = r'C:\costruprex\backend\datasets\roboflow\master_dataset\train\labels'
files = os.listdir(d)

patterns = ['Buildings', 'Road', 'Waterbody', 'Vegetation', 'Empty-Land']
matrix = {p: Counter() for p in patterns}
matrix['Unknown'] = Counter()

for f in files:
    if not f.endswith('.txt'): continue
    
    group = "Unknown"
    for p in patterns:
        if p.lower() in f.lower():
            group = p
            break
            
    p_path = os.path.join(d, f)
    if os.path.getsize(p_path) == 0:
        continue
        
    try:
        with open(p_path, 'r') as f_in:
            for line in f_in:
                parts = line.split()
                if parts:
                    cid = parts[0]
                    matrix[group][cid] += 1
    except:
        pass

print("--- CLASS ID MATRIX ---")
for group, counts in matrix.items():
    if sum(counts.values()) > 0:
        print(f"Dataset Group: {group}")
        for cid, count in counts.items():
            print(f"  ID {cid}: {count} annotations")
print("--- END ---")
