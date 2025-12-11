"""Simple DB helpers for the Multi-Domain Intelligence Platform."""
import sqlite3
from pathlib import Path

# 
# Database path
# 
DB_PATH = Path(__file__).parents[2] / 'DATA' / 'intelligence_platform.db'

# 
# Connection helper
# 
def get_connection():
    """Return a SQLite connection with row factory for dict-like access."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

# 
# DB initialization
# 
def initialize_db():
    """Create required tables if they do not exist (idempotent)."""
    schema = """
    CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT UNIQUE NOT NULL,
        password_hash TEXT NOT NULL,
        role TEXT NOT NULL
    );

    CREATE TABLE IF NOT EXISTS cyber_incidents (
        incident_id INTEGER PRIMARY KEY,
        category TEXT,
        severity TEXT,
        reported_at TEXT,
        resolved_at TEXT,
        assigned_to TEXT,
        description TEXT
    );

    CREATE TABLE IF NOT EXISTS datasets_metadata (
        dataset_id INTEGER PRIMARY KEY,
        name TEXT,
        rows INTEGER,
        size_mb REAL,
        owner TEXT,
        source TEXT
    );

    CREATE TABLE IF NOT EXISTS it_tickets (
        ticket_id INTEGER PRIMARY KEY,
        priority TEXT,
        status TEXT,
        created_at TEXT,
        resolved_at TEXT,
        assigned_to TEXT,
        description TEXT
    );
    """
    conn = get_connection()
    cur = conn.cursor()
    cur.executescript(schema)
    conn.commit()
    conn.close()

# 
# User helper functions
# 
def get_user_by_username(username: str):
    """Fetch a user by username. Returns dict or None if not found."""
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT * FROM users WHERE username = ?", (username,))
    row = cur.fetchone()
    conn.close()
    if row:
        return dict(row)
    return None

def insert_user(user: dict):
    """Insert a new user into the users table."""
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        "INSERT INTO users (username, password_hash, role) VALUES (?, ?, ?)",
        (user["username"], user["password_hash"], user["role"])
    )
    conn.commit()
    conn.close()
