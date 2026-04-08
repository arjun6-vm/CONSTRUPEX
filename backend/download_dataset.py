import os
from roboflow import Roboflow

def main():
    # Set up the download directory
    base_dir = os.path.dirname(os.path.abspath(__file__))
    download_dir = os.path.join(base_dir, "datasets", "roboflow")
    os.makedirs(download_dir, exist_ok=True)
    
    # Roboflow expects to download to the current working directory
    # so we change to our target directory first
    os.chdir(download_dir)
    
    print(f"Downloading dataset to: {download_dir}")
    
    try:
        rf = Roboflow(api_key="0GQNtZHdoHOkcGQccmEz")
        project = rf.workspace("roof-lauf0").project("buildings-e7kcx")
        version = project.version(1)
        dataset = version.download("yolov8")
        
        print(f"\n✅ Dataset downloaded successfully!")
        print(f"Location: {dataset.location}")
        
        # Save the path to a text file so our training service can find it automatically
        with open(os.path.join(base_dir, "latest_dataset_path.txt"), "w") as f:
            f.write(dataset.location)
            
    except Exception as e:
        print(f"❌ Error downloading dataset: {e}")

if __name__ == "__main__":
    main()
