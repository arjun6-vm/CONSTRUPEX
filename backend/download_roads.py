import os
from roboflow import Roboflow

def main():
    # Set up the download directory
    base_dir = os.path.dirname(os.path.abspath(__file__))
    download_dir = os.path.join(base_dir, "datasets", "roboflow", "roads")
    os.makedirs(download_dir, exist_ok=True)
    
    # Roboflow expects to download to the current working directory
    # so we change to our target directory first
    os.chdir(download_dir)
    
    print(f"Downloading road dataset to: {download_dir}")
    
    try:
        rf = Roboflow(api_key="0GQNtZHdoHOkcGQccmEz")
        project = rf.workspace("tatenda-chigwende-hdjeu").project("road-detection-xmcui")
        version = project.version(1)
        dataset = version.download("yolov8")
        
        print(f"\n✅ Road Dataset downloaded successfully!")
        print(f"Location: {dataset.location}")
            
    except Exception as e:
        print(f"❌ Error downloading dataset: {e}")

if __name__ == "__main__":
    main()
