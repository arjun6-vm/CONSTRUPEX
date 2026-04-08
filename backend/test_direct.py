from app import app, db, User, Project
from flask_jwt_extended import create_access_token

with app.app_context():
    client = app.test_client()
    user = User.query.first()
    if not user:
        print("No user found")
        exit()
        
    token = create_access_token(identity=str(user.id))
    headers = {"Authorization": f"Bearer {token}"}
    
    proj = Project.query.filter_by(user_id=user.id).first()
    if not proj:
        print("No project found")
        exit()
        
    print(f"Testing for project {proj.id}")
    
    # 1. Test KML Predict
    kml_files = [f for f in proj.files if f.file_type == 'kml']
    if kml_files:
        print(f"Testing KML predict for file {kml_files[0].id}...")
        res = client.post(f"/api/projects/{proj.id}/kml/{kml_files[0].id}/predict", headers=headers)
        with open("error.log", "w") as f:
            f.write(res.data.decode('utf-8'))
    
    # 2. Test Change Detection
    img_files = [f for f in proj.files if f.file_type == 'image']
    if len(img_files) >= 2:
        print("Testing Change Detection...")
        import traceback
        try:
            res = client.post(f"/api/projects/{proj.id}/change-detection", headers=headers, json={
                "image_filename_1": img_files[0].filename,
                "image_filename_2": img_files[1].filename
            })
            print("Change Det Output:", res.status_code)
        except Exception as e:
            with open("cd_error.txt", "w") as f:
                f.write(traceback.format_exc())
            print("Change Det failed! Exception written to cd_error.txt")
