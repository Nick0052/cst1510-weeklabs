"""Simple CRUD for it_tickets."""

from .db import get_connection


def insert(ticket_dict):
    conn = get_connection()
    cur = conn.cursor()
    columns = ', '.join(ticket_dict.keys())
    placeholders = ', '.join(['?'] * len(ticket_dict))
    cur.execute(
        f'INSERT INTO it_tickets ({columns}) VALUES ({placeholders})',
        tuple(ticket_dict.values())
    )
    conn.commit()
    conn.close()


def list_all(limit=100):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        'SELECT * FROM it_tickets ORDER BY ticket_id DESC LIMIT ?',
        (limit,)
    )
    rows = cur.fetchall()
    conn.close()
    return [dict(r) for r in rows]


def update(ticket_id, updates):
    conn = get_connection()
    cur = conn.cursor()
    set_clause = ", ".join([f"{k} = ?" for k in updates.keys()])
    params = list(updates.values()) + [ticket_id]
    cur.execute(f"UPDATE it_tickets SET {set_clause} WHERE ticket_id = ?", params)
    conn.commit()
    conn.close()
