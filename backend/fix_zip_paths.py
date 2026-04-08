import zipfile
import os

def fix_zip_paths(zip_path, output_path):
    print(f"Opening {zip_path}...")
    with zipfile.ZipFile(zip_path, 'r') as zip_read:
        with zipfile.ZipFile(output_path, 'w', compression=zipfile.ZIP_DEFLATED) as zip_write:
            for item in zip_read.infolist():
                # Replace backslashes with forward slashes
                new_name = item.filename.replace('\\', '/')
                
                # Check if it's a directory (ends with a slash)
                # ZIP internal entries usually handle this by having names like 'dir/'
                
                print(f"Adding: {new_name}")
                
                # Read original data
                data = zip_read.read(item.filename)
                
                # Write to new ZIP with the new name
                zip_write.writestr(new_name, data)

if __name__ == "__main__":
    original_zip = r'backend\master_dataset.zip'
    temp_zip = r'backend\master_dataset_fixed.zip'
    
    if os.path.exists(original_zip):
        fix_zip_paths(original_zip, temp_zip)
        print("Replacement successful.")
        
        # Backup original and replace
        backup_zip = r'backend\master_dataset_original.zip'
        if os.path.exists(backup_zip):
            os.remove(backup_zip)
        
        os.rename(original_zip, backup_zip)
        os.rename(temp_zip, original_zip)
        print(f"Original ZIP backed up to {backup_zip}")
        print(f"Fixed ZIP saved to {original_zip}")
    else:
        print(f"Error: {original_zip} not found.")
