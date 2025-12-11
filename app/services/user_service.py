"""Simple user-related business logic (Option A)."""

from app.data import db
from app.data import users as users_repo


def initialize():
    """Initialize the database and user table."""
    db.initialize_db()


def register_user(username, password_hash, role='student'):
    """Register a new user in the system."""
    db.initialize_db()  # Ensure DB exists
    users_repo.create_user(username, password_hash, role)


def find_user(username):
    """Return a user record if it exists, else None."""
    return users_repo.get_user_by_username(username)
