import sys
sys.path.insert(0, 'C:/costruprex/satellite_integration_workspace/backend')

from satellite_detector import SatelliteDetector
import numpy as np
import cv2
import os

def test_satellite_detector():
    print("Testing SatelliteDetector...")

    # Test 1: Instantiation
    try:
        detector = SatelliteDetector()
        print("✓ SatelliteDetector instantiated successfully")
    except Exception as e:
        print(f"✗ Failed to instantiate SatelliteDetector: {e}")
        return

    # Test 2: Detection on synthetic image with rectangle
    try:
        print("Testing detection on synthetic image with rectangle...")
        img = np.full((640, 640, 3), 128, dtype=np.uint8)
        cv2.rectangle(img, (200, 200), (400, 400), (255, 255, 255), -1)
        cv2.imwrite('test_rectangle.jpg', img)

        result = detector.detect_constructions('test_rectangle.jpg')
        print(f"✓ Detection completed: {len(result)} detections found")

        if result:
            print(f"✓ First detection details: class={result[0]['class']}, confidence={result[0]['confidence']:.2f}")

        os.remove('test_rectangle.jpg')
    except Exception as e:
        print(f"✗ Detection test failed: {e}")

    # Test 3: Detection from bytes
    try:
        print("Testing detection from bytes...")
        img = np.full((640, 640, 3), 128, dtype=np.uint8)
        cv2.rectangle(img, (150, 150), (450, 450), (255, 255, 255), -1)
        success, img_bytes = cv2.imencode('.jpg', img)
        img_bytes = img_bytes.tobytes()

        result = detector.detect_constructions_from_bytes(img_bytes)
        print(f"✓ Byte detection completed: {len(result)} detections found")

        if result:
            print(f"✓ First byte detection details: class={result[0]['class']}, confidence={result[0]['confidence']:.2f}")
    except Exception as e:
        print(f"✗ Byte detection test failed: {e}")

    print("All tests completed!")

if __name__ == "__main__":
    test_satellite_detector()
