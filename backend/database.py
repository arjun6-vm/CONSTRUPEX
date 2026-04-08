
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy import text

# Initialize SQLAlchemy with no settings
# We will init_app in app.py
db = SQLAlchemy()

def init_db(app):
    """
    Initialize the database with the Flask app.
    Ensures PostGIS extension is enabled.
    """
    db.init_app(app)
    
    with app.app_context():
        # Enable PostGIS extension if it doesn't verify
        if 'postgresql' in app.config['SQLALCHEMY_DATABASE_URI']:
            try:
                db.session.execute(text('CREATE EXTENSION IF NOT EXISTS postgis;'))
                db.session.commit()
                print("✅ PostGIS extension verification success.")
            except Exception as e:
                print(f"⚠️  PostGIS extension check failed (might already exist or permissions issue): {e}")
                db.session.rollback()
        else:
            print("SQLite/Other DB detected. Skipping PostGIS extension check.")
            db.create_all()

