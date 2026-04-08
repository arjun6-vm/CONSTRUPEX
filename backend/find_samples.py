import os

def find_sample_for_id(target_id):
    d = r'C:\costruprex\backend\datasets\roboflow\master_dataset\train\labels'
    for f in os.listdir(d):
        p = os.path.join(d, f)
        if os.path.getsize(p) > 0:
            with open(p, 'r') as f_in:
                for line in f_in:
                    if line.startswith(f"{target_id} "):
                        return f
    return None

ids = [1, 2, 4]
for tid in ids:
    sample = find_sample_for_id(tid)
    print(f"Sample for ID {tid}: {sample}")
