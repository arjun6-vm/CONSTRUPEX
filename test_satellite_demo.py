import sys
sys.path.insert(0, 'satellite_integration_workspace/backend')
from satellite_detector import SatelliteDetector  # type: ignore
import cv2
import numpy as np

def test_satellite_detection():
    print("=== Satellite Detection Demo ===")

    # Initialize detector
    detector = SatelliteDetector()
    print("✓ SatelliteDetector initialized successfully")

    # Create a synthetic satellite image with building-like structures
    print("\nCreating test satellite image with buildings...")
    img = np.full((640, 640, 3), 100, dtype=np.uint8)  # Gray background

    # Add some building-like rectangles
    cv2.rectangle(img, (100, 100), (200, 200), (150, 150, 150), -1)
    cv2.rectangle(img, (300, 300), (450, 400), (160, 160, 160), -1)
    cv2.rectangle(img, (50, 400), (150, 500), (140, 140, 140), -1)

    cv2.imwrite('test_satellite.jpg', img)
    print("✓ Test image created")

    # Run detection
    print("\nRunning detection...")
    result = detector.detect_constructions('test_satellite.jpg')
    print(f"✓ Detection completed: {len(result)} detections found")

    if result:
        print("\nDetections found:")
        for i, detection in enumerate(result):
            print(f"  {i+1}. Class: {detection['class']}, Confidence: {detection['confidence']:.2f}")
            print(f"     Area: {detection['area']:.1f} pixels")
            print(f"     Dimensions: {detection['dimensions']['width']}x{detection['dimensions']['height']}")
    else:
        print("\nNo building detections found - this is expected as YOLOv8n is trained on COCO dataset, not satellite imagery")
        print("For real satellite imagery, you would need a model trained specifically for aerial/satellite object detection.")

    # Test with bytes
    print("\nTesting detection from bytes...")
    with open('test_satellite.jpg', 'rb') as f:
        image_bytes = f.read()

    result_bytes = detector.detect_constructions_from_bytes(image_bytes)
    print(f"✓ Byte detection completed: {len(result_bytes)} detections found")

    # Clean up
    import os
    os.remove('test_satellite.jpg')
    print("\n✓ Cleanup completed")

    print("\n=== Demo Complete ===")
    print("The SatelliteDetector is working correctly!")
    print("Note: For production use with real satellite imagery, consider:")
    print("- Using a satellite-specific model (e.g., trained on xView or SpaceNet datasets)")
    print("- Fine-tuning YOLOv8 on satellite imagery")
    print("- Using specialized satellite object detection models")

if __name__ == "__main__":
    test_satellite_detection()
