import os
from roboflow import Roboflow
import logging
from typing import List, Dict, Any

logger = logging.getLogger(__name__)

class RoboflowIntegration:
    def __init__(self, api_key: str):
        """
        Initialize Roboflow integration with API key.
        """
        self.api_key = api_key
        self.rf = Roboflow(api_key=api_key)
        logger.info("Roboflow integration initialized")

    def list_projects(self) -> List[Dict[str, Any]]:
        """
        List all projects in the Roboflow workspace.

        Returns:
            List of project information
        """
        try:
            workspace = self.rf.workspace()
            projects = workspace.projects()
            project_list = []

            # Debug: print what we get
            print(f"Projects type: {type(projects)}")
            print(f"Projects: {projects}")

            # Handle different possible return types
            if isinstance(projects, list):
                for project in projects:
                    if hasattr(project, 'id'):
                        project_info = {
                            'id': project.id,
                            'name': project.name if hasattr(project, 'name') else 'Unknown',
                            'type': project.type if hasattr(project, 'type') else 'Unknown',
                            'created': project.created if hasattr(project, 'created') else None,
                            'updated': project.updated if hasattr(project, 'updated') else None,
                            'model_type': project.model_type if hasattr(project, 'model_type') else 'unknown'
                        }
                        project_list.append(project_info)
                    else:
                        # If it's a string, treat it as project ID
                        project_list.append({
                            'id': project,
                            'name': project,
                            'type': 'Unknown',
                            'created': None,
                            'updated': None,
                            'model_type': 'unknown'
                        })
            else:
                # If projects is not a list, try to iterate or handle as single item
                try:
                    for project in projects:
                        project_list.append({
                            'id': str(project),
                            'name': str(project),
                            'type': 'Unknown',
                            'created': None,
                            'updated': None,
                            'model_type': 'unknown'
                        })
                except:
                    project_list.append({
                        'id': str(projects),
                        'name': str(projects),
                        'type': 'Unknown',
                        'created': None,
                        'updated': None,
                        'model_type': 'unknown'
                    })

            logger.info(f"Found {len(project_list)} projects")
            return project_list

        except Exception as e:
            logger.error(f"Error listing projects: {e}")
            return []

    def get_project(self, project_id: str):
        """
        Get a specific project by ID.

        Args:
            project_id: The project ID

        Returns:
            Project object or None if not found
        """
        try:
            project = self.rf.project(project_id)
            logger.info(f"Retrieved project: {project.name}")
            return project
        except Exception as e:
            logger.error(f"Error getting project {project_id}: {e}")
            return None

    def train_model(self, project_id: str, model_name: str = "construction-detector", epochs: int = 100):
        """
        Train a model on a Roboflow project.

        Args:
            project_id: The project ID to train on
            model_name: Name for the trained model
            epochs: Number of training epochs

        Returns:
            Training result or None if failed
        """
        try:
            project = self.get_project(project_id)
            if not project:
                return None

            # Start training
            model = project.train(
                model_type="yolov8",
                model_name=model_name,
                epochs=epochs,
                patience=20,
                save_period=10,
                cache_images=True,
                batch_size=16,
                optimizer="Adam",
                lr=0.001,
                momentum=0.9,
                weight_decay=0.0005,
                augment=True,
                cos_lr=True,
                resume=False
            )

            logger.info(f"Training started for project {project_id}")
            return model

        except Exception as e:
            logger.error(f"Error training model: {e}")
            return None

    def deploy_model(self, project_id: str, model_version: int = 1):
        """
        Deploy a trained model for inference.

        Args:
            project_id: The project ID
            model_version: Version number of the model to deploy

        Returns:
            Deployed model object or None if failed
        """
        try:
            project = self.get_project(project_id)
            if not project:
                return None

            # Get the specific model version
            model = project.version(model_version)

            # Deploy the model
            model.deploy(model_type="yolov8", model_path=f"runs/detect/train{model_version}")

            logger.info(f"Model version {model_version} deployed for project {project_id}")
            return model

        except Exception as e:
            logger.error(f"Error deploying model: {e}")
            return None

    def predict_image(self, project_id: str, image_path: str, model_version: int = 1, confidence: float = 0.25):
        """
        Make predictions on an image using a deployed model.

        Args:
            project_id: The project ID
            image_path: Path to the image file
            model_version: Version number of the model to use
            confidence: Confidence threshold for predictions

        Returns:
            List of predictions
        """
        try:
            project = self.get_project(project_id)
            if not project:
                return []

            model = project.version(model_version).model

            # Make prediction
            prediction = model.predict(image_path, confidence=confidence)

            # Parse predictions
            predictions = []
            for pred in prediction:
                pred_data = {
                    'class': pred['class'],
                    'confidence': pred['confidence'],
                    'x': pred['x'],
                    'y': pred['y'],
                    'width': pred['width'],
                    'height': pred['height']
                }
                predictions.append(pred_data)

            logger.info(f"Made {len(predictions)} predictions on {image_path}")
            return predictions

        except Exception as e:
            logger.error(f"Error making prediction: {e}")
            return []

    def upload_dataset(self, project_id: str, dataset_path: str, annotation_format: str = "yolov8"):
        """
        Upload a dataset to a Roboflow project.

        Args:
            project_id: The project ID
            dataset_path: Path to the dataset folder
            annotation_format: Format of annotations (yolov8, coco, etc.)

        Returns:
            Upload result or None if failed
        """
        try:
            project = self.get_project(project_id)
            if not project:
                return None

            # Upload dataset
            dataset = project.upload(
                dataset_path=dataset_path,
                annotation_format=annotation_format,
                split="train"
            )

            logger.info(f"Dataset uploaded to project {project_id}")
            return dataset

        except Exception as e:
            logger.error(f"Error uploading dataset: {e}")
            return None

    def download_dataset(self, project_id: str, version: int = 1, format: str = "yolov8"):
        """
        Download a dataset from Roboflow.

        Args:
            project_id: The project ID
            version: Dataset version to download
            format: Format to download in

        Returns:
            Path to downloaded dataset or None if failed
        """
        try:
            project = self.get_project(project_id)
            if not project:
                return None

            dataset = project.version(version).download(format)

            logger.info(f"Dataset downloaded from project {project_id}")
            return dataset.location

        except Exception as e:
            logger.error(f"Error downloading dataset: {e}")
            return None
