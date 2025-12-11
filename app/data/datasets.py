"""
Simple CRUD for datasets_metadata table.
"""

from app.data.db import get_connection


def insert(dataset_dict: dict):
    """Insert a new dataset metadata record."""
    conn = get_connection()
    cur = conn.cursor()

    columns = ", ".join(dataset_dict.keys())
    placeholders = ", ".join(["?"] * len(dataset_dict))

    cur.execute(
        f"INSERT INTO datasets_metadata ({columns}) VALUES ({placeholders})",
        tuple(dataset_dict.values())
    )

    conn.commit()
    conn.close()


def list_all(limit: int = 100):
    """List the most recent datasets."""
    conn = get_connection()
    cur = conn.cursor()

    cur.execute(
        "SELECT * FROM datasets_metadata ORDER BY dataset_id DESC LIMIT ?",
        (limit,)
    )

    rows = cur.fetchall()
    conn.close()
    return [dict(r) for r in rows]


def get_by_id(dataset_id: int):
    """Retrieve a single dataset record."""
    conn = get_connection()
    cur = conn.cursor()

    cur.execute(
        "SELECT * FROM datasets_metadata WHERE dataset_id = ?",
        (dataset_id,)
    )

    row = cur.fetchone()
    conn.close()

    return dict(row) if row else None


def update(dataset_id: int, updates: dict):
    """Update dataset metadata."""
    conn = get_connection()
    cur = conn.cursor()

    set_clause = ", ".join([f"{k} = ?" for k in updates.keys()])
    params = list(updates.values()) + [dataset_id]

    cur.execute(
        f"UPDATE datasets_metadata SET {set_clause} WHERE dataset_id = ?",
        params
    )

    conn.commit()
    conn.close()


def delete(dataset_id: int):
    """Delete a dataset metadata entry."""
    conn = get_connection()
    cur = conn.cursor()

    cur.execute(
        "DELETE FROM datasets_metadata WHERE dataset_id = ?",
        (dataset_id,)
    )

    conn.commit()
    conn.close()
