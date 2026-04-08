import sys
import os
from werkzeug.security import generate_password_hash

# Add current directory to path so imports work
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app import app, db, User

def create_admin():
    with app.app_context():
        # Check if user exists
        if User.query.filter_by(username='admin').first():
            print("User 'admin' already exists.")
            return

        # Create admin user
        hashed_password = generate_password_hash('password123', method='pbkdf2:sha256')
        new_user = User(
            username='admin', 
            password_hash=hashed_password,
            email='admin@construprex.com'
        )
        db.session.add(new_user)
        db.session.commit()
        print("✅ Successfully created user: admin / password123")

if __name__ == '__main__':
    create_admin()
