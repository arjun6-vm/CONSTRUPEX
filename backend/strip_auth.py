import re

APP_PATH = "backend/app.py"

def strip_auth():
    with open(APP_PATH, 'r', encoding='utf-8') as f:
        content = f.read()

    # ongoing Simplification: Comment out @jwt_required
    # We use regex to handle varying whitespace
    content = re.sub(r'^\s*@jwt_required\(\)\s*$', '# @jwt_required() # Removed for Phase 10', content, flags=re.MULTILINE)

    # Mock get_jwt_identity
    # Pattern: user_id = get_jwt_identity()
    content = re.sub(r'(\w+)\s*=\s*get_jwt_identity\(\)', r'\1 = 1 # mocked for Phase 10', content)
    
    # Also handle: current_user_id = get_jwt_identity()
    # The regex above handles it if single variable assignment.

    with open(APP_PATH, 'w', encoding='utf-8') as f:
        f.write(content)
    
    print("✅ Auth stripped from app.py")

if __name__ == '__main__':
    strip_auth()
