import os
import shutil
from ultralytics import YOLO
import logging

logger = logging.getLogger(__name__)

class ModelTrainer:
    def __init__(self):
        """
        Initialize the model trainer for local training.
        """
        self.model = None

    def train_yolov8_model(self, data_yaml_path: str, epochs: int = 100, model_size: str = 'yolov8m.pt'):
        """
        Train a YOLOv8 model using local dataset.

        Args:
            data_yaml_path: Path to data.yaml file
            epochs: Number of training epochs
            model_size: YOLOv8 model size ('yolov8n.pt', 'yolov8s.pt', 'yolov8m.pt', 'yolov8l.pt', 'yolov8x.pt')

        Returns:
            Trained model path or None if failed
        """
        try:
            # Load the model
            self.model = YOLO(model_size)

            # Train the model
            results = self.model.train(
                data=data_yaml_path,
                epochs=epochs,
                imgsz=640,
                batch=16,
                name='satellite_construction_detector',
                project='trained_models',
                exist_ok=True,
                pretrained=True,
                optimizer='Adam',
                lr0=0.001,
                momentum=0.9,
                weight_decay=0.0005,
                augment=True,
                cos_lr=True,
                patience=20,
                save_period=10
            )

            logger.info("Model training completed successfully")
            return results.save_dir

        except Exception as e:
            logger.error(f"Error training model: {e}")
            return None

    def convert_coco_to_yolo(self, coco_dataset_path: str, output_path: str):
        """
        Convert COCO format dataset to YOLO format.

        Args:
            coco_dataset_path: Path to COCO dataset
            output_path: Output path for YOLO format dataset
        """
        try:
            import json

            logger.info(f"Converting COCO dataset from {coco_dataset_path} to YOLO format at {output_path}")

            # Create output directories
            os.makedirs(os.path.join(output_path, 'images', 'train'), exist_ok=True)
            os.makedirs(os.path.join(output_path, 'images', 'valid'), exist_ok=True)
            os.makedirs(os.path.join(output_path, 'labels', 'train'), exist_ok=True)
            os.makedirs(os.path.join(output_path, 'labels', 'valid'), exist_ok=True)

            # Process each split separately
            for split in ['train', 'valid']:
                split_dir = os.path.join(coco_dataset_path, split)
                ann_file = os.path.join(split_dir, '_annotations.coco.json')

                if not os.path.exists(ann_file):
                    logger.warning(f"Annotations file not found for {split}: {ann_file}")
                    continue

                with open(ann_file, 'r') as f:
                    coco_data = json.load(f)

                # Process images and annotations for this split
                for img_info in coco_data['images']:
                    img_file = img_info['file_name']
                    img_id = img_info['id']
                    img_width = img_info['width']
                    img_height = img_info['height']

                    # Copy image
                    src_path = os.path.join(split_dir, img_file)
                    dst_path = os.path.join(output_path, 'images', split, img_file)
                    if os.path.exists(src_path):
                        shutil.copy2(src_path, dst_path)

                    # Find annotations for this image
                    img_annotations = [ann for ann in coco_data['annotations'] if ann['image_id'] == img_id]

                    # Create YOLO label file
                    label_file = os.path.join(output_path, 'labels', split, f"{img_file.split('.')[0]}.txt")
                    with open(label_file, 'w') as f:
                        for ann in img_annotations:
                            # Convert bbox to YOLO format (x_center, y_center, width, height normalized)
                            bbox = ann['bbox']
                            x_center = (bbox[0] + bbox[2]/2) / img_width
                            y_center = (bbox[1] + bbox[3]/2) / img_height
                            width = bbox[2] / img_width
                            height = bbox[3] / img_height

                            # Write YOLO label (assuming single class 'building' with class id 0)
                            f.write(f"0 {x_center:.6f} {y_center:.6f} {width:.6f} {height:.6f}\n")

            # Create data.yaml with absolute paths
            abs_output_path = os.path.abspath(output_path)
            data_yaml = f"""
train: {os.path.join(abs_output_path, 'images', 'train')}
val: {os.path.join(abs_output_path, 'images', 'valid')}

nc: 1
names: ['building']
"""

            with open(os.path.join(output_path, 'data.yaml'), 'w') as f:
                f.write(data_yaml)

            logger.info("Dataset conversion completed")
            return os.path.join(output_path, 'data.yaml')

        except Exception as e:
            logger.error(f"Error converting dataset: {e}")
            return None
                    
def main():
    """
    Main function to train models with downloaded datasets.
    """
    # Initialize trainer
    trainer = ModelTrainer()
    # Define dataset paths
    datasets = [
        r"C:\Users\carju\Downloads\Satellite Building Segmentation.v1i.coco-mmdetection",
        r"C:\Users\carju\Downloads\Building Detection From Satellite Images.v1i.coco-mmdetection",
        r"C:\Users\carju\Downloads\cap dataset"
    ]

    # Convert and train on each dataset
    for i, dataset_path in enumerate(datasets):
        logger.info(f"Processing dataset {i+1}/{len(datasets)}: {dataset_path}")

        # Convert to YOLO format
        output_path = f"satellite_integration_workspace/datasets/dataset_{i+1}"
        data_yaml = trainer.convert_coco_to_yolo(dataset_path, output_path)

        if data_yaml:
            # Train the model
            model_path = trainer.train_yolov8_model(data_yaml, epochs=50)
            if model_path:
                logger.info(f"Model trained successfully: {model_path}")
            else:
                logger.error(f"Failed to train model on dataset {dataset_path}")
        else:
            logger.error(f"Failed to convert dataset {dataset_path}")


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    main()
