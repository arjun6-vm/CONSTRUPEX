from app import app, db, User, Project, ProjectFile
import requests

def test():
    with app.app_context():
        target_proj = None
        img1 = None
        img2 = None
        target_user = None
        
        for user in User.query.all():
            projs = Project.query.filter_by(user_id=user.id).all()
            for proj in projs:
                images = ProjectFile.query.filter_by(project_id=proj.id, file_type="image").all()
                real = [img for img in images if 'fake' not in img.filename]
                if len(real) >= 2:
                    target_proj = proj
                    target_user = user
                    img1 = real[0]
                    img2 = real[1]
                    break
            if target_proj:
                break
                
        if not target_proj:
            print("No valid projects found for any user")
            return
            
        from flask_jwt_extended import create_access_token
        token = create_access_token(identity=str(target_user.id))
                
        if not target_proj:
            print("Arjun has no valid projects")
            return
            
        print("Testing on Project:", target_proj.id)
        resp = requests.post(
            f"http://localhost:5000/api/projects/{target_proj.id}/change-detection",
            headers={"Authorization": f"Bearer {token}"},
            json={"image_filename_1": img1.filename, "image_filename_2": img2.filename}
        )
        print("Status", resp.status_code)
        print(resp.text)
        
test()
