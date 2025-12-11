"""User CRUD functions (simple implementation)."""

from .db import get_connection


def create_user(username, password_hash, role='student'):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        'INSERT INTO users (username, password_hash, role) VALUES (?, ?, ?)',
        (username, password_hash, role)
    )
    conn.commit()
    conn.close()


def get_user_by_username(username):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute('SELECT * FROM users WHERE username = ?', (username,))
    row = cur.fetchone()
    conn.close()
    return dict(row) if row else None


def list_users():
    conn = get_connection()
    cur = conn.cursor()
    cur.execute('SELECT id, username, role FROM users ORDER BY id')
    rows = cur.fetchall()
    conn.close()
    return [dict(r) for r in rows]


def delete_user(username):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute('DELETE FROM users WHERE username = ?', (username,))
    conn.commit()
    conn.close()
