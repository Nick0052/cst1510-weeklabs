#!/usr/bin/env python3
# Auth script from canvas

import bcrypt
import os

USERS_FILE = "users.txt"

def ensure_file():
    if not os.path.exists(USERS_FILE):
        with open(USERS_FILE, "w") as f:
            pass

def hash_password(password: str) -> bytes:
    return bcrypt.hashpw(password.encode(), bcrypt.gensalt())

def verify_password(password: str, hashed: bytes) -> bool:
    return bcrypt.checkpw(password.encode(), hashed)

def register_user():
    ensure_file()
    username = input("Enter new username: ")
    password = input("Enter password: ")
    role = input("Enter role (e.g. admin/user): ")
    pw_hash = hash_password(password)
    with open(USERS_FILE, "a") as f:
        f.write(f"{username},{pw_hash.decode()},{role}\n")
    print("User registered.")

def login_user():
    ensure_file()
    username = input("Enter username: ")
    password = input("Enter password: ")
    with open(USERS_FILE, "r") as f:
        for line in f:
            stored_username, stored_hash, role = line.strip().split(",")
            if stored_username == username:
                if verify_password(password, stored_hash.encode()):
                    print(f"Login success. Role: {role}")
                    return
                print("Wrong password.")
                    
