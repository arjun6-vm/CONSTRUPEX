from PIL import Image, ImageDraw
import os

img_path = r'C:\costruprex\backend\datasets\roboflow\master_dataset\train\images\Buildings-1_urban_0003_0_66060c572a13bd0c8551c5ec.jpg'
lbl_path = r'C:\costruprex\backend\datasets\roboflow\master_dataset\train\labels\Buildings-1_urban_0003_0_66060c572a13bd0c8551c5ec.txt'

if not os.path.exists(img_path) or not os.path.exists(lbl_path):
    print(f"Files not found: {img_path} or {lbl_path}")
    exit(1)

img = Image.open(img_path)
draw = ImageDraw.Draw(img)
w, h = img.size

with open(lbl_path, 'r') as f:
    for line in f:
        cid, x, y, bw, bh = map(float, line.split())
        x1 = (x - bw/2) * w
        y1 = (y - bh/2) * h
        x2 = (x + bw/2) * w
        y2 = (y + bh/2) * h
        draw.rectangle([x1, y1, x2, y2], outline="red", width=3)
        draw.text((x1, y1), f"ID:{int(cid)}", fill="red")

save_path = r'c:\costruprex\backend\verify_annotations.jpg'
img.save(save_path)
print(f"Saved verified image to {save_path}")
