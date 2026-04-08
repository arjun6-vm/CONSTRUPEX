from app import app, db, User, Project
from flask_jwt_extended import create_access_token
import traceback

app.testing = True

def run():
    with app.app_context():
        client = app.test_client()
        user = User.query.first()
        if not user:
            print("No user.")
            return
        token = create_access_token(identity=str(user.id))
        headers = {"Authorization": f"Bearer {token}"}
        
        proj = Project.query.filter_by(user_id=user.id).first()
        if not proj:
            # Create a project if none
            proj = Project(name="Test", user_id=user.id, latitude=0, longitude=0)
            db.session.add(proj)
            db.session.commit()
            
        # Create dummy image files
        import os
        import numpy as np
        import cv2
        os.makedirs(f"uploads/{proj.id}", exist_ok=True)
        cv2.imwrite(f"uploads/{proj.id}/test1.jpg", np.zeros((10,10,3), dtype=np.uint8))
        cv2.imwrite(f"uploads/{proj.id}/test2.jpg", np.zeros((10,10,3), dtype=np.uint8))
        
        try:
            res = client.post(f"/api/projects/{proj.id}/change-detection", headers=headers, json={
                "image_filename_1": "test1.jpg",
                "image_filename_2": "test2.jpg"
            })
            print("Change Det Output:", res.status_code)
            print("Response:", res.data.decode('utf-8'))
        except Exception as e:
            print("--- EXCEPTION CAUGHT ---")
            traceback.print_exc()

if __name__ == "__main__":
    run()
