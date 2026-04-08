from app import app, db, User, Project, ProjectFile
import os
import change_detection

def test():
    with app.app_context():
        user = User.query.filter_by(username="arjun").first()
        if not user:
            print("no user arjun")
            return
            
        img1 = None
        img2 = None
        target_proj = None
        projs = Project.query.all()
        for proj in projs:
            images = ProjectFile.query.filter_by(project_id=proj.id, file_type="image").all()
            real_images = [img for img in images if 'fake' not in img.filename]
            if len(real_images) >= 2:
                print(f"Found {len(real_images)} real images in project {proj.id}")
                img1 = real_images[0]
                img2 = real_images[1]
                target_proj = proj
                break
                
        if not img1:
            print("No project has 2 real images")
            return
            
        p1 = os.path.join(app.config['UPLOAD_FOLDER'], target_proj.id, img1.filename)
        p2 = os.path.join(app.config['UPLOAD_FOLDER'], target_proj.id, img2.filename)
        
        print("Path 1:", p1, "Exists?", os.path.exists(p1))
        print("Path 2:", p2, "Exists?", os.path.exists(p2))
        
        cd = change_detection.ChangeDetector(app.config['PROCESSED_IMAGES_FOLDER'])
        res = cd.detect_changes(p1, p2)
        print("Result:", res)

test()
