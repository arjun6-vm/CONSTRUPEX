import os
import sys
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from roboflow_integration import RoboflowIntegration
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def test_roboflow_integration():
    """Test Roboflow integration functionality."""

    # Initialize with API key
    api_key = "0GQNtZHdoHOkcGQccmEz"  # Replace with your actual API key
    rf_integration = RoboflowIntegration(api_key)

    print("🔍 Listing Roboflow projects...")

    # List projects
    projects = rf_integration.list_projects()

    if projects:
        print(f"✅ Found {len(projects)} projects:")
        for i, project in enumerate(projects, 1):
            print(f"  {i}. {project['name']} (ID: {project['id']}) - Type: {project['type']}")

        # Test getting a specific project (using the first one)
        if projects:
            first_project_id = projects[0]['id']
            print(f"\n🔍 Testing project access for: {first_project_id}")
            project = rf_integration.get_project(first_project_id)
            if project:
                print(f"✅ Successfully accessed project: {project.name}")
            else:
                print("❌ Failed to access project")
    else:
        print("❌ No projects found or error occurred")

    print("\n🎯 Roboflow integration test completed!")

if __name__ == "__main__":
    test_roboflow_integration()
