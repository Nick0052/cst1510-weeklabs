"""
Simple CRUD for cyber_incidents table.
"""

from app.data.db import get_connection


def insert(incident_dict: dict):
    """Insert a new cybersecurity incident row."""
    conn = get_connection()
    cur = conn.cursor()

    columns = ", ".join(incident_dict.keys())
    placeholders = ", ".join(["?"] * len(incident_dict))

    cur.execute(
        f"INSERT INTO cyber_incidents ({columns}) VALUES ({placeholders})",
        tuple(incident_dict.values())
    )

    conn.commit()
    conn.close()


def list_all(limit: int = 100):
    """Return the latest cyber incidents."""
    conn = get_connection()
    cur = conn.cursor()

    cur.execute(
        "SELECT * FROM cyber_incidents ORDER BY incident_id DESC LIMIT ?",
        (limit,)
    )

    rows = cur.fetchall()
    conn.close()

    return [dict(r) for r in rows]


def get_by_id(incident_id: int):
    """Return a single incident by ID."""
    conn = get_connection()
    cur = conn.cursor()

    cur.execute(
        "SELECT * FROM cyber_incidents WHERE incident_id = ?",
        (incident_id,)
    )

    row = cur.fetchone()
    conn.close()

    return dict(row) if row else None


def delete(incident_id: int):
    """Delete an incident."""
    conn = get_connection()
    cur = conn.cursor()

    cur.execute(
        "DELETE FROM cyber_incidents WHERE incident_id = ?",
        (incident_id,)
    )

    conn.commit()
    conn.close()


def update(incident_id, updates):
    conn = get_connection()
    cur = conn.cursor()
    set_clause = ", ".join([f"{k} = ?" for k in updates.keys()])
    params = list(updates.values()) + [incident_id]
    cur.execute(f"UPDATE cyber_incidents SET {set_clause} WHERE incident_id = ?", params)
    conn.commit()
    conn.close()
