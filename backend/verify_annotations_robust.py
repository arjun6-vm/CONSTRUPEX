from PIL import Image, ImageDraw
import os

labels_dir = r'C:\costruprex\backend\datasets\roboflow\master_dataset\train\labels'
images_dir = r'C:\costruprex\backend\datasets\roboflow\master_dataset\train\images'

# Find any file starting with Buildings
building_labels = [f for f in os.listdir(labels_dir) if f.startswith('Buildings-1') and f.endswith('.txt')]

found = False
for lbl_name in building_labels:
    lbl_path = os.path.join(labels_dir, lbl_name)
    if os.path.getsize(lbl_path) > 0:
        img_name = lbl_name.replace('.txt', '.jpg')
        img_path = os.path.join(images_dir, img_name)
        if os.path.exists(img_path):
            print(f"Verifying: {img_path}")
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
            found = True
            break

if not found:
    print("No suitable building images found.")
