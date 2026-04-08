import sys
import os
from werkzeug.security import generate_password_hash

sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app import app, db, User

def reset_password():
    with app.app_context():
        user = User.query.filter_by(username='admin').first()
        if user:
            # Use default method
            user.password_hash = generate_password_hash('password123')
            db.session.commit()
            print("✅ Password reset for 'admin' to 'password123'")
        else:
            print("❌ User 'admin' not found")

if __name__ == '__main__':
    reset_password()
