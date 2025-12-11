"""Streamlit entry point for the Multi-Domain Intelligence Platform.

Run with:
    streamlit run main.py
"""

import streamlit as st
import bcrypt
import pandas as pd
from pathlib import Path
from app.services.user_service import find_user, register_user, initialize
from app.data.db import get_connection


# APP STARTUP
def seed_csv_data():
    """Load CSV data into SQLite database if tables are empty."""
    db = get_connection()
    cur = db.cursor()

    # FIXED PATH: DATA folder lives in the SAME directory as main.py
    data_path = Path(__file__).resolve().parent / "DATA"

    # Load Cyber Incidents
    cyber = pd.read_csv(data_path / "cyber_incidents.csv")
    cyber.to_sql("cyber_incidents", db, if_exists="replace", index=False)

    # Load IT Tickets
    tickets = pd.read_csv(data_path / "it_tickets.csv")
    tickets.to_sql("it_tickets", db, if_exists="replace", index=False)

    # Load Dataset Metadata
    meta = pd.read_csv(data_path / "datasets_metadata.csv")
    meta.to_sql("datasets_metadata", db, if_exists="replace", index=False)

    db.commit()
    db.close()


def setup():
    """Initialize DB on app start."""
    initialize()
    seed_csv_data()


# -----------------------------------------------------
#  ROLE PROTECTION FUNCTION  ← REQUIRED BY OTHER DASHES
# -----------------------------------------------------
def protected_page(required_roles):
    """
    Prevents unauthorized users from accessing a dashboard.
    
    Example:
        protected_page(["admin", "data"])
    """
    user = st.session_state.get("user")
    if not user:
        st.error("You must be logged in to view this page.")
        st.stop()

    user_role = user.get("role", "").lower()

    if user_role not in [r.lower() for r in required_roles]:
        st.error("🚫 You do not have permission to access this page.")
        st.stop()


# LOGIN + REGISTER PAGE
def login_page():
    st.title("🔐 Multi-Domain Intelligence Platform")

    mode = st.radio("Select an option:", ["Login", "Register"])

    username = st.text_input("Username")
    password = st.text_input("Password", type="password")

    # REGISTER MODE
    if mode == "Register":
        role = st.selectbox("Select role", ["student", "analyst", "cyber", "data", "it", "admin"])

        if st.button("Create Account"):
            if not username.strip() or not password.strip():
                st.error("Username and password cannot be empty.")
                return

            if find_user(username):
                st.error("This username already exists.")
                return

            hashed = bcrypt.hashpw(password.encode(), bcrypt.gensalt()).decode()
            register_user(username, hashed, role)

            st.success("Account created successfully! You can now log in.")
            st.rerun()

        return

    # LOGIN MODE
    if mode == "Login":
        if st.button("Login"):
            user = find_user(username)
            if not user:
                st.error("User does not exist.")
                return

            if bcrypt.checkpw(password.encode(), user['password_hash'].encode()):
                st.session_state["logged_in"] = True
                st.session_state["user"] = user
                st.success("Login successful")
                st.rerun()
            else:
                st.error("Incorrect password")


# DASHBOARD ROUTER
def dashboard_router():
    user = st.session_state.get("user", {})
    role = user.get("role", "").lower()

    st.sidebar.title("Navigation")
    st.sidebar.write(f"Logged in as: **{user.get('username','')}** ({role})")

    pages_for_role = {
        "student": ["Cybersecurity"],
        "cyber": ["Cybersecurity"],
        "data": ["Data Science"],
        "it": ["IT Operations"],
        "analyst": ["Cybersecurity", "Data Science"],
        "admin": ["Cybersecurity", "Data Science", "IT Operations"]
    }

    allowed = pages_for_role.get(role, ["Cybersecurity"])
    page = st.sidebar.radio("Select dashboard", allowed)

    if st.sidebar.button("Logout"):
        st.session_state.clear()
        st.rerun()

    if page == "Cybersecurity":
        from pages.cyber_dashboard import cyber_dashboard
        cyber_dashboard()
    elif page == "Data Science":
        from pages.data_dashboard import data_dashboard
        data_dashboard()
    elif page == "IT Operations":
        from pages.it_dashboard import it_dashboard
        it_dashboard()


# MAIN
def main():
    setup()

    if "logged_in" not in st.session_state:
        st.session_state["logged_in"] = False

    if st.session_state["logged_in"]:
        dashboard_router()
    else:
        login_page()


if __name__ == "__main__":
    main()
