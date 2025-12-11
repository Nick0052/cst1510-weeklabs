"""Simple command-line auth utility using bcrypt and the SQLite users table.

Usage (examples):
    python auth.py register alice password123 student
    python auth.py login alice password123
    python auth.py list
"""

import sys

try:
    import bcrypt
except Exception:
    print("bcrypt not installed - please install dependencies with 'pip install -r requirements.txt'")
    raise

from app.data import db
from app.data import users as users_repo


def hash_password(plain_password: str) -> str:
    pw = plain_password.encode('utf-8')
    hashed = bcrypt.hashpw(pw, bcrypt.gensalt())
    return hashed.decode('utf-8')


def verify_password(plain_password: str, hashed: str) -> bool:
    try:
        return bcrypt.checkpw(plain_password.encode('utf-8'), hashed.encode('utf-8'))
    except Exception:
        return False


def cmd_register(username, password, role='student'):
    db.initialize_db()
    existing = users_repo.get_user_by_username(username)

    if existing:
        print(f"User {username} already exists.")
        return

    hashed = hash_password(password)
    users_repo.create_user(username, hashed, role)
    print(f"Registered user {username} with role {role}.")


def interactive_register():
    """CLI register mode if no args are given."""
    db.initialize_db()
    print("\n=== Register New User ===")
    username = input("New username: ").strip()
    password = input("New password: ").strip()
    role = input("Role (student/admin): ").strip() or "student"

    existing = users_repo.get_user_by_username(username)
    if existing:
        print("User already exists.")
        return

    hashed = hash_password(password)
    users_repo.create_user(username, hashed, role)
    print(f"Created user: {username} ({role})")


def cmd_login(username, password):
    user = users_repo.get_user_by_username(username)

    if not user:
        print("No such user.")
        return

    if verify_password(password, user['password_hash']):
        print(f"Login successful. Welcome {username} (role={user['role']}).")
    else:
        print("Invalid password.")


def cmd_list():
    db.initialize_db()
    for u in users_repo.list_users():
        print(f"{u['id']}: {u['username']} ({u['role']})")


if __name__ == '__main__':
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(1)

    cmd = sys.argv[1].lower()

    if cmd == 'register':
        if len(sys.argv) >= 4:
            _, _, username, password, *rest = sys.argv
            role = rest[0] if rest else 'student'
            cmd_register(username, password, role)
        else:
            interactive_register()

    elif cmd == 'login' and len(sys.argv) >= 4:
        _, _, username, password = sys.argv[:4]
        cmd_login(username, password)

    elif cmd == 'list':
        cmd_list()

    else:
        print(__doc__)
