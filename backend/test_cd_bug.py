from app import app, db, User, Project, ProjectFile
import requests

def run():
    print("Testing change detection end point")
    with app.app_context():
        user = User.query.filter_by(username="testuser").first()
        if not user:
            print("No testuser found")
            return
        
        proj = Project.query.filter_by(user_id=user.id).first()
        if not proj:
            print("No project found")
            return
            
        print("Project ID:", proj.id)
        
        images = ProjectFile.query.filter(ProjectFile.project_id==proj.id).all()
        if len(images) < 2:
            import os
            os.makedirs(os.path.join(app.config['UPLOAD_FOLDER'], proj.id), exist_ok=True)
            with open(os.path.join(app.config['UPLOAD_FOLDER'], proj.id, "fake1.jpg"), "w") as f:
                f.write("fake1")
            with open(os.path.join(app.config['UPLOAD_FOLDER'], proj.id, "fake2.jpg"), "w") as f:
                f.write("fake2")
            f1 = ProjectFile(project_id=proj.id, filename="fake1.jpg", original_filename="fake1.jpg", file_type="image", file_size=5)
            f2 = ProjectFile(project_id=proj.id, filename="fake2.jpg", original_filename="fake2.jpg", file_type="image", file_size=5)
            db.session.add(f1)
            db.session.add(f2)
            db.session.commit()
            print("Created fake images")
            
        images = ProjectFile.query.filter(ProjectFile.project_id==proj.id).all()
        f1 = images[0].filename
        f2 = images[1].filename
        
        print(f"Comparing {f1} and {f2}")
        
        from flask_jwt_extended import create_access_token
        token = create_access_token(identity=str(user.id))
        
        client = app.test_client()
        resp = client.post(f'/api/projects/{proj.id}/change-detection', headers={
            'Authorization': f'Bearer {token}'
        }, json={
            'image_filename_1': f1,
            'image_filename_2': f2
        })
        
        print("Status:", resp.status_code)
        import json
        with open("cd_out.json", "w") as f:
            json.dump(resp.json, f, indent=2)

if __name__ == "__main__":
    run()
