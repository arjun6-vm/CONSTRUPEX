import os
from roboflow import Roboflow

def main():
    # Set up the download directory
    base_dir = os.path.dirname(os.path.abspath(__file__))
    download_dir = os.path.join(base_dir, "datasets", "roboflow", "vegetation")
    os.makedirs(download_dir, exist_ok=True)
    
    os.chdir(download_dir)
    print(f"Downloading vegetation dataset to: {download_dir}")
    
    try:
        rf = Roboflow(api_key="0GQNtZHdoHOkcGQccmEz")
        project = rf.workspace("project-p39vn").project("vegetation-3-t29k3")
        version = project.version(6) # The user specified version 6
        dataset = version.download("yolov8")
        
        print(f"\n✅ Vegetation Dataset downloaded successfully!")
        print(f"Location: {dataset.location}")
            
    except Exception as e:
        print(f"❌ Error downloading dataset: {e}")

if __name__ == "__main__":
    main()
