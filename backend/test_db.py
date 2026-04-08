from app import app, db, Project, DetectionResult

with app.app_context():
    projects = Project.query.all()
    print("Projects:", [p.id for p in projects])
    results = DetectionResult.query.all()
    print("Results:", [r.id for r in results])
    
    # Try one specific
    if results:
        r = results[0]
        print("Test get:", DetectionResult.query.get(r.id))
