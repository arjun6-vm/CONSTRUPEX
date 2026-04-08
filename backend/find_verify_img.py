import os

labels_dir = r'c:\costruprex\backend\datasets\roboflow\master_dataset\train\labels'
images_dir = r'c:\costruprex\backend\datasets\roboflow\master_dataset\train\images'

files = [f for f in os.listdir(labels_dir) if f.endswith('.txt')]
for f in files:
    path = os.path.join(labels_dir, f)
    if os.path.getsize(path) > 500: # High count of annotations
        print(f"File with many annotations: {f}")
        img_name = f.replace('.txt', '.jpg')
        if os.path.exists(os.path.join(images_dir, img_name)):
            print(f"IMAGE PATH: {os.path.join(images_dir, img_name)}")
            break
