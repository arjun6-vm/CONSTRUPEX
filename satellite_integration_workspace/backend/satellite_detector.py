import cv2
import numpy as np
from ultralytics import YOLO
from shapely.geometry import Polygon
from shapely.ops import transform
from pyproj import Transformer
import logging
from typing import List, Dict, Any
import os

logger = logging.getLogger(__name__)

class SatelliteDetector:
    def __init__(self, model_path: str = 'yolov8m.pt'):
        """
        Initialize the satellite detector with YOLOv8 model.
        Args:
            model_path: Path to the YOLOv8 model weights
        """
        try:
            self.model = YOLO(model_path)
            logger.info(f"Loaded YOLO model from {model_path}")
        except Exception as e:
            logger.error(f"Failed to load model: {e}")
            raise

        # Transformer for coordinate conversion (assuming image is in WGS84)
        self.transformer = Transformer.from_crs("EPSG:4326", "EPSG:3857", always_xy=True)

        # Define relevant classes for satellite imagery
        self.relevant_classes = ['building', 'house', 'apartment', 'skyscraper']

    def detect_constructions(self, image_path: str) -> List[Dict[str, Any]]:
        """
        Detect constructions in satellite imagery.

        Args:
            image_path: Path to the satellite image

        Returns:
            List of detected constructions with coordinates, confidence, etc.
        """
        try:
            # Run YOLO detection
            results = self.model(image_path, conf=0.25, iou=0.45)

            detections = []
            for result in results:
                boxes = result.boxes
                if boxes is not None:
                    for box in boxes:
                        # Get bounding box coordinates
                        x1, y1, x2, y2 = box.xyxy[0].cpu().numpy()
                        confidence = float(box.conf[0].cpu().numpy())
                        class_id = int(box.cls[0].cpu().numpy())

                        # Get class name
                        class_name = self.model.names[class_id]

                        # Filter for relevant construction classes
                        if class_name in self.relevant_classes:
                            # Calculate area and dimensions
                            width = x2 - x1
                            height = y2 - y1
                            area = width * height

                            # Convert pixel coordinates to geographic coordinates (simplified)
                            # This would need actual georeferencing data in production
                            lat, lon = self._pixel_to_geo(x1 + width/2, y1 + height/2, image_path)

                            detection = {
                                'bbox': [x1, y1, x2, y2],
                                'confidence': confidence,
                                'class': class_name,
                                'coordinates': f"{lon},{lat}",
                                'area': area,
                                'dimensions': {'width': width, 'height': height}
                            }
                            detections.append(detection)

            logger.info(f"Detected {len(detections)} constructions in {image_path}")
            return detections

        except Exception as e:
            logger.error(f"Error detecting constructions: {e}")
            return []

    def detect_constructions_from_bytes(self, image_bytes: bytes) -> List[Dict[str, Any]]:
        """
        Detect constructions from image bytes.

        Args:
            image_bytes: Raw image bytes

        Returns:
            List of detected constructions
        """
        try:
            # Convert bytes to numpy array
            nparr = np.frombuffer(image_bytes, np.uint8)
            image = cv2.imdecode(nparr, cv2.IMREAD_COLOR)

            # Save temporarily for YOLO processing
            temp_path = 'temp_detection.jpg'
            cv2.imwrite(temp_path, image)

            # Run detection
            detections = self.detect_constructions(temp_path)

            # Clean up
            if os.path.exists(temp_path):
                os.remove(temp_path)

            return detections

        except Exception as e:
            logger.error(f"Error detecting from bytes: {e}")
            return []

    def _pixel_to_geo(self, x: float, y: float, image_path: str) -> tuple:
        """
        Convert pixel coordinates to geographic coordinates.
        This is a simplified implementation - in production, this would use
        actual georeferencing information from the image metadata.

        Args:
            x, y: Pixel coordinates
            image_path: Path to image (for potential metadata extraction)

        Returns:
            Tuple of (latitude, longitude)
        """
        # Placeholder implementation - returns dummy coordinates
        # In production, this would extract actual geo coordinates from image EXIF
        # or world file data
        base_lat, base_lon = 28.6139, 77.2090  # Delhi coordinates as example

        # Simple conversion assuming 1 pixel = ~1 meter at zoom level
        pixel_size_meters = 1.0
        lat_offset = (y - 320) * pixel_size_meters / 111320  # Rough conversion
        lon_offset = (x - 320) * pixel_size_meters / (111320 * np.cos(np.radians(base_lat)))

        return base_lat + lat_offset, base_lon + lon_offset
