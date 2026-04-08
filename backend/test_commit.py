from app import app, db, DetectionResult, Project, User
import uuid
import datetime
import traceback

with app.app_context():
    try:
        user = User.query.first()
        proj = Project.query.filter_by(user_id=user.id).first()
        
        result = {
            'success': True,
            'change_map_path': f"change_diff_{uuid.uuid4()}.jpg",
            'change_score': 16.0,
            'change_area_pixels': 1600.0,
            'timestamp': datetime.datetime.utcnow().isoformat()
        }
        
        change_result = DetectionResult(
            project_id=proj.id,
            result_type='change_detection',
            confidence_score=None,
            detection_data=result,
            processed_image_path=result['change_map_path']
        )
        
        db.session.add(change_result)
        db.session.commit()
        print("Commit SUCCESS!")
    except Exception as e:
        print("Commit FAILED!")
        traceback.print_exc()
