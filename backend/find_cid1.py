import os

def find_cid1(split):
    d = fr'C:\costruprex\backend\datasets\roboflow\master_dataset\{split}\labels'
    if not os.path.exists(d): return
    for f in os.listdir(d):
        p = os.path.join(d, f)
        if os.path.getsize(p) > 0:
            with open(p, 'r') as f_in:
                content = f_in.read()
                if '1 ' in content:
                    print(f"Found ID 1 in {split}: {f}")
                    return

find_cid1('train')
find_cid1('valid')
find_cid1('test')
