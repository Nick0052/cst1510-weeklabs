#!/usr/bin/env python3

import sqlite3
import os
import getpass
import bcrypt
import csv
from typing import Optional, Any, Dict, List, Tuple

DB_FILE = "app_data.db"
USERS_FILE = "users.txt"

SCHEMA = {
    "users": (
        "CREATE TABLE IF NOT EXISTS users ("
        "username TEXT PRIMARY KEY,"
        "password_hash TEXT NOT NULL,"
        "role TEXT NOT NULL"
        ")"
    ),
    "cyber_incidents": (
        "CREATE TABLE IF NOT EXISTS cyber_incidents ("
        "id INTEGER PRIMARY KEY AUTOINCREMENT,"
        "title TEXT NOT NULL,"
        "description TEXT,"
        "severity TEXT,"
        "date_reported TEXT"
        ")"
    ),
    "datasets_metadata": (
        "CREATE TABLE IF NOT EXISTS datasets_metadata ("
        "id INTEGER PRIMARY KEY AUTOINCREMENT,"
        "name TEXT NOT NULL,"
        "description TEXT,"
        "owner TEXT,"
        "created_at TEXT"
        ")"
    ),
    "it_tickets": (
        "CREATE TABLE IF NOT EXISTS it_tickets ("
        "id INTEGER PRIMARY KEY AUTOINCREMENT,"
        "summary TEXT NOT NULL,"
        "description TEXT,"
        "status TEXT,"
        "priority TEXT,"
        "created_at TEXT,"
        "updated_at TEXT,"
        "assigned_to TEXT"
        ")"
    ),
}

class DatabaseManager:
    def __init__(self, db_path: str = DB_FILE):
        self.db_path = db_path
        self.conn: Optional[sqlite3.Connection] = None

    def connect(self):
        self.conn = sqlite3.connect(self.db_path)
        self.conn.row_factory = sqlite3.Row

    def close(self):
        if self.conn:
            self.conn.commit()
            self.conn.close()
            self.conn = None

    def execute(self, query: str, params: Tuple = ()):
        if self.conn is None:
            self.connect()
        cur = self.conn.cursor()
        cur.execute(query, params)
        return cur

    def executemany(self, query: str, seq_of_params: List[Tuple]):
        if self.conn is None:
            self.connect()
        cur = self.conn.cursor()
        cur.executemany(query, seq_of_params)
        return cur

    def create_schema(self):
        for name, ddl in SCHEMA.items():
            self.execute(ddl)
        self.conn.commit()


def hash_password(password: str) -> str:
    return bcrypt.hashpw(password.encode(), bcrypt.gensalt()).decode()


def verify_password(password: str, hashed: str) -> bool:
    return bcrypt.checkpw(password.encode(), hashed.encode())


def migrate_users_from_file(db: DatabaseManager, users_file: str = USERS_FILE):
    if not os.path.exists(users_file):
        return

    with open(users_file, "r") as f:
        lines = [ln.strip() for ln in f if ln.strip()]

    to_insert = []
    for line in lines:
        parts = line.split(",")
        if len(parts) < 3:
            continue
        username, pw_hash, role = parts[0], parts[1], parts[2]
        to_insert.append((username, pw_hash, role))

    if to_insert:
        db.executemany(
            "INSERT OR REPLACE INTO users (username, password_hash, role) VALUES (?, ?, ?)",
            to_insert
        )
        db.conn.commit()


def create_record(db: DatabaseManager, table: str, data: Dict[str, Any]) -> int:
    cols = ", ".join(data.keys())
    placeholders = ", ".join(["?"] * len(data))
    query = f"INSERT INTO {table} ({cols}) VALUES ({placeholders})"
    cur = db.execute(query, tuple(data.values()))
    db.conn.commit()
    return cur.lastrowid


def read_records(db: DatabaseManager, table: str, where: str = "", params: Tuple = ()):
    query = f"SELECT * FROM {table}"
    if where:
        query += f" WHERE {where}"
    return db.execute(query, params).fetchall()


def update_record(db: DatabaseManager, table: str, record_id: int, data: Dict[str, Any]):
    assignments = ", ".join([f"{k} = ?" for k in data.keys()])
    query = f"UPDATE {table} SET {assignments} WHERE id = ?"
    params = tuple(data.values()) + (record_id,)
    db.execute(query, params)
    db.conn.commit()


def delete_record(db: DatabaseManager, table: str, record_id: int):
    db.execute(f"DELETE FROM {table} WHERE id = ?", (record_id,))
    db.conn.commit()


# --------------------------------------------
#  CSV LOADING WITHOUT PANDAS
# --------------------------------------------
def load_csv_to_table(db: DatabaseManager, csv_path: str, table: str, if_exists="append"):
    if not os.path.exists(csv_path):
        return

    with open(csv_path, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        rows = list(reader)

    if not rows:
        return

    # If replacing table contents:
    if if_exists == "replace":
        db.execute(f"DELETE FROM {table}")

    # Insert rows manually
    cols = rows[0].keys()
    col_list = ", ".join(cols)
    placeholders = ", ".join(["?"] * len(cols))
    query = f"INSERT INTO {table} ({col_list}) VALUES ({placeholders})"

    data = [tuple(row[col] for col in cols) for row in rows]
    db.executemany(query, data)
    db.conn.commit()


def get_table_columns(db: DatabaseManager, table: str, include_id=True):
    cur = db.execute(f"PRAGMA table_info({table})")
    cols = [row[1] for row in cur.fetchall()]
    if not include_id and "id" in cols:
        cols.remove("id")
    return cols


def register_cli(db: DatabaseManager):
    username = input("Username: ")
    password = getpass.getpass("Password: ")
    role = input("Role: ")
    pw_hash = hash_password(password)
    try:
        db.execute(
            "INSERT INTO users (username, password_hash, role) VALUES (?, ?, ?)",
            (username, pw_hash, role)
        )
        db.conn.commit()
    except sqlite3.IntegrityError:
        print("User exists.")


def login_cli(db: DatabaseManager):
    username = input("Username: ")
    password = getpass.getpass("Password: ")
    row = db.execute("SELECT * FROM users WHERE username = ?", (username,)).fetchone()
    if not row:
        print("User not found.")
        return None
    if verify_password(password, row["password_hash"]):
        print("Login success.")
        return username
    print("Bad password.")
    return None


def main():
    db = DatabaseManager()
    db.connect()
    db.create_schema()
    print("Database system ready.")
    db.close()


if __name__ == "__main__":
    main()
