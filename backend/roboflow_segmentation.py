"""
Roboflow Segmentation Service
Uses the official inference-sdk to run the general-segmentation-api-7 workflow
for detecting: water, road, building, crop land, empty land, forest land
"""
from inference_sdk import InferenceHTTPClient

# Default configuration
ROBOFLOW_API_URL = "https://serverless.roboflow.com"
ROBOFLOW_API_KEY = "0GQNtZHdoHOkcGQccmEz"
WORKSPACE_NAME = "arjun-7m9vb"
WORKFLOW_ID = "general-segmentation-api-7"
DEFAULT_CLASSES = "water, road, building, crop land, empty land, forest land"

def segment_image(image_path, classes=None):
    """
    Run segmentation workflow on an image file via Roboflow SDK.

    Args:
        image_path: Absolute path to the image file on disk.
        classes: Comma-separated string of class names to detect.
                 Defaults to the 6 standard land-use classes.

    Returns:
        The raw result dict from the Roboflow workflow.
    """
    if classes is None:
        classes = DEFAULT_CLASSES

    # Initialize client
    # The new workflows engine uses detect.roboflow.com by default
    client = InferenceHTTPClient(
        api_url=ROBOFLOW_API_URL,
        api_key=ROBOFLOW_API_KEY
    )

    try:
        # Run workflow on the image file
        result = client.run_workflow(
            workspace_name=WORKSPACE_NAME,
            workflow_id=WORKFLOW_ID,
            images={
                "image": image_path
            },
            parameters={
                "classes": classes
            },
            use_cache=True
        )
        return result
    except Exception as e:
        print(f"Error in Roboflow inference-sdk segmentation: {str(e)}")
        raise e
