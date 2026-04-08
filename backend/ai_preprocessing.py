
import cv2
import numpy as np
from PIL import Image
import io
import os

class AIPreprocessor:
    """
    Handles image preprocessing for satellite imagery to improve detection accuracy.
    """
    
    @staticmethod
    def apply_clahe(image_bytes: bytes) -> bytes:
        """
        Applies Contrast Limited Adaptive Histogram Equalization (CLAHE)
        to enhance local contrast and edge definition in satellite images.
        """
        # Convert bytes to numpy array
        nparr = np.frombuffer(image_bytes, np.uint8)
        img = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
        
        # Convert to LAB color space
        lab = cv2.cvtColor(img, cv2.COLOR_BGR2LAB)
        l, a, b = cv2.split(lab)
        
        # Apply CLAHE to L-channel
        clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8,8))
        cl = clahe.apply(l)
        
        # Merge channels
        limg = cv2.merge((cl, a, b))
        final = cv2.cvtColor(limg, cv2.COLOR_LAB2BGR)
        
        # Convert back to bytes
        is_success, buffer = cv2.imencode(".jpg", final)
        return buffer.tobytes()

    @staticmethod
    def enhance_full_pipeline(image_bytes: bytes) -> bytes:
        """
        Applies the full enhancement pipeline: CLAHE + Unsharp Masking.
        Efficiently handles the image in memory without multiple encoding/decoding steps.
        """
        # 1. Convert bytes to numpy array (Decode)
        nparr = np.frombuffer(image_bytes, np.uint8)
        img = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
        
        # 2. Apply CLAHE (Contrast)
        lab = cv2.cvtColor(img, cv2.COLOR_BGR2LAB)
        l, a, b = cv2.split(lab)
        clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8,8))
        cl = clahe.apply(l)
        limg = cv2.merge((cl, a, b))
        enhanced_contrast = cv2.cvtColor(limg, cv2.COLOR_LAB2BGR)
        
        # 3. Apply Sharpening (Edges)
        gaussian = cv2.GaussianBlur(enhanced_contrast, (0, 0), 3.0)
        final_image = cv2.addWeighted(enhanced_contrast, 1.5, gaussian, -0.5, 0, enhanced_contrast)
        
        # 4. Convert back to bytes (Encode)
        is_success, buffer = cv2.imencode(".jpg", final_image)
        return buffer.tobytes()

    @staticmethod
    def apply_sharpening(image):
        """
        Apply Unsharp Masking to sharpen building edges.
        """
        gaussian = cv2.GaussianBlur(image, (0, 0), 3.0)
        unsharp_image = cv2.addWeighted(image, 1.5, gaussian, -0.5, 0, image)
        return unsharp_image

    @staticmethod
    def tile_image(image_path: str, tile_size: int = 640, overlap: float = 0.2):
        """
        Splits a large satellite image into overlapping tiles for SAHI-style inference.
        Returns a list of temporary tile paths and their coordinates (x, y).
        """
        img = cv2.imread(image_path)
        h, w, _ = img.shape
        
        step = int(tile_size * (1 - overlap))
        tiles = []
        
        # Create tiles directory
        tile_dir = os.path.join(os.path.dirname(image_path), "tiles")
        os.makedirs(tile_dir, exist_ok=True)
        
        for y in range(0, h, step):
            for x in range(0, w, step):
                # Calculate tile boundaries
                x_end = min(x + tile_size, w)
                y_end = min(y + tile_size, h)
                x_start = max(0, x_end - tile_size) # Ensure fixed size if possible
                y_start = max(0, y_end - tile_size)
                
                # Crop tile
                tile = img[y_start:y_end, x_start:x_end]
                
                # Save tile
                tile_filename = f"tile_{x_start}_{y_start}.jpg"
                tile_path = os.path.join(tile_dir, tile_filename)
                cv2.imwrite(tile_path, tile)
                
                tiles.append({
                    "path": tile_path,
                    "x_offset": x_start,
                    "y_offset": y_start,
                    "width": x_end - x_start,
                    "height": y_end - y_start
                })
                
        return tiles, tile_dir

    @staticmethod
    def cleanup_tiles(tile_dir: str):
        """Removes temporary tile directory"""
        try:
            import shutil
            shutil.rmtree(tile_dir)
        except Exception as e:
            print(f"Error cleaning up tiles: {e}")
