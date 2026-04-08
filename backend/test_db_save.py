from app import app, db, User, Project, DetectionResult
import json

def run():
    with app.app_context():
        # Get the fake result we created previously
        user = User.query.filter_by(username="testuser").first()
        proj = Project.query.filter_by(user_id=user.id).first()
        results = DetectionResult.query.filter_by(project_id=proj.id, result_type='image_detection').all()
        
        # We look for the one we modified
        res0 = results[0]
        print(f"Result {res0.id} detection_data:")
        print(json.dumps(res0.detection_data, indent=2))

if __name__ == "__main__":
    run()
