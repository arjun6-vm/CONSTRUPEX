import sys
import os

# Add current directory to path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app import app, db, User

def check_users():
    with app.app_context():
        print(f"DB URI: {app.config['SQLALCHEMY_DATABASE_URI']}")
        users = User.query.all()
        print(f"Users found: {len(users)}")
        for u in users:
            print(f"User: {u.username}, Email: {u.email}, Hash: {u.password_hash[:20]}...")

if __name__ == '__main__':
    check_users()
