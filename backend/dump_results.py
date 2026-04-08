import json
from app import app, db, DetectionResult

with app.app_context():
    result = DetectionResult.query.filter_by(result_type='kml_prediction').order_by(DetectionResult.processed_at.desc()).first()
    if result:
        with open('latest_result.json', 'w') as f:
            json.dump(result.detection_data, f, indent=2)
        print("Done")
    else:
        print("No results found.")
