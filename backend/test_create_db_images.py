from app import app, db, User, Project, ProjectFile
from flask_jwt_extended import create_access_token
import os
import numpy as np
import cv2
import uuid

def run():
    with app.app_context():
        user = User.query.filter_by(username="testuser").first()
        if not user:
            print("No testuser.")
            return
            
        proj = Project.query.filter_by(user_id=user.id).first()
        if not proj:
            proj = Project(name="Fake Change Det Proj", user_id=user.id, latitude=0, longitude=0)
            db.session.add(proj)
            db.session.commit()
            
        os.makedirs(f"uploads/{proj.id}", exist_ok=True)
        img1_path = f"uploads/{proj.id}/{uuid.uuid4()}_test1.jpg"
        img2_path = f"uploads/{proj.id}/{uuid.uuid4()}_test2.jpg"
        cv2.imwrite(img1_path, np.zeros((10,10,3), dtype=np.uint8))
        cv2.imwrite(img2_path, np.zeros((10,10,3), dtype=np.uint8))
        
        pf1 = ProjectFile(filename=os.path.basename(img1_path), original_filename="test1.jpg", file_type="image", file_path=img1_path, file_size=100, project_id=proj.id)
        pf2 = ProjectFile(filename=os.path.basename(img2_path), original_filename="test2.jpg", file_type="image", file_path=img2_path, file_size=100, project_id=proj.id)
        
        db.session.add(pf1)
        db.session.add(pf2)
        db.session.commit()
        print(f"Created real DB images for proj {proj.id}!")

if __name__ == "__main__":
    run()
