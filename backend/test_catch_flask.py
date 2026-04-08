from app import app, db, User, Project
from flask_jwt_extended import create_access_token
import traceback

app.testing = True

def run():
    with app.app_context():
        client = app.test_client()
        user = User.query.first()
        token = create_access_token(identity=str(user.id))
        headers = {"Authorization": f"Bearer {token}"}
        
        proj = Project.query.filter_by(user_id=user.id).first()
        
        img_files = [f for f in proj.files if f.file_type == 'image']
        if len(img_files) >= 2:
            try:
                res = client.post(f"/api/projects/{proj.id}/change-detection", headers=headers, json={
                    "image_filename_1": img_files[0].filename,
                    "image_filename_2": img_files[1].filename
                })
                print("Change Det Output:", res.status_code, res.data.decode('utf-8'))
            except Exception as e:
                print("--- EXCEPTION CAUGHT ---")
                traceback.print_exc()

if __name__ == "__main__":
    run()
