import os
from roboflow import Roboflow

def main():
    # Set up the download directory
    base_dir = os.path.dirname(os.path.abspath(__file__))
    download_dir = os.path.join(base_dir, "datasets", "roboflow", "waterbodies")
    os.makedirs(download_dir, exist_ok=True)
    
    os.chdir(download_dir)
    print(f"Downloading waterbodies dataset to: {download_dir}")
    
    try:
        rf = Roboflow(api_key="0GQNtZHdoHOkcGQccmEz")
        project = rf.workspace("firesmokewater").project("water_bodies")
        version = project.version(1)
        dataset = version.download("yolov8")
        
        print(f"\n✅ Waterbodies Dataset downloaded successfully!")
        print(f"Location: {dataset.location}")
            
    except Exception as e:
        print(f"❌ Error downloading dataset: {e}")

if __name__ == "__main__":
    main()
