from app import app, db, DetectionResult
import traceback

def inspect_db():
    with app.app_context():
        try:
            results = DetectionResult.query.all()
            print("Loaded", len(results), "results successfully.")
        except Exception as e:
            with open("orm_error.txt", "w") as f:
                f.write(traceback.format_exc())

if __name__ == "__main__":
    inspect_db()
