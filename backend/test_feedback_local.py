from app import app, db, User, Project, DetectionResult
from flask_jwt_extended import create_access_token
import traceback

app.testing = True

def run():
    with app.app_context():
        client = app.test_client()
        user = User.query.filter_by(username="testuser").first()
        if not user:
            print("No testuser.")
            return
        
        token = create_access_token(identity=str(user.id))
        headers = {"Authorization": f"Bearer {token}"}
        
        proj = Project.query.filter_by(user_id=user.id).first()
        if not proj:
            print("No project found.")
            return
            
        fake_res = DetectionResult(
            project_id=proj.id,
            result_type='kml_prediction',
            detection_data={
                "analysis_results": [{
                    "category": "building",
                    "overall_status": "legal"
                }]
            }
        )
        db.session.add(fake_res)
        db.session.commit()
        res0 = fake_res
        print(f"Testing feedback on KML result {res0.id}...")
        
        try:
            resp = client.post(f"/api/projects/{proj.id}/results/{res0.id}/feedback", headers=headers, json={
                "item_index": 0,
                "image_index": 0,
                "status": "confirmed"
            })
            print("Status:", resp.status_code)
            print("Response:", resp.text)
        except Exception as e:
            print("Exception:")
            traceback.print_exc()

if __name__ == "__main__":
    run()
