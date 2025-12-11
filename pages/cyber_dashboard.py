import os
import streamlit as st
import pandas as pd
import plotly.express as px
from app.data import incidents


def cyber_dashboard():
    st.header("Cybersecurity Dashboard")
    st.write("Phishing spike detection, incident list and CRUD.")

    # -----------------------------
    # SECTION 1 — DATABASE CRUD ONLY
    # -----------------------------
    st.subheader("🗂 Incident Database (app.data.incidents)")

    # Insert form
    with st.expander("Create Incident"):
        with st.form("create_inc"):
            incident_id = st.text_input("Incident ID")
            title = st.text_input("Title")
            category = st.selectbox("Category", ["phishing", "malware", "other"])
            severity = st.slider("Severity", 1, 5, 3)
            assigned_to = st.text_input("Assigned to")
            submitted = st.form_submit_button("Create")

            if submitted:
                rec = dict(
                    incident_id=incident_id,
                    title=title,
                    category=category,
                    severity=severity,
                    status="Open",
                    opened_at=pd.Timestamp.utcnow().isoformat(),
                    assigned_to=assigned_to
                )
                incidents.insert(rec)
                st.success("Inserted new incident")

    # List + edit DB incidents
    rows = incidents.list_all(limit=500)
    if rows:
        df = pd.DataFrame(rows)
        st.subheader("Database Incidents")

        edited = st.data_editor(df, num_rows="dynamic")

        if st.button("💾 Save Changes to Database"):
            for _, r in edited.iterrows():
                updates = {
                    "title": r["title"],
                    "category": r["category"],
                    "severity": int(r.get("severity") or 0),
                    "status": r.get("status"),
                    "assigned_to": r.get("assigned_to"),
                    "resolution_time_minutes": r.get("resolution_time_minutes"),
                }
                incidents.update(r["incident_id"], updates)

            st.success("Updated incidents in database")

        # ------------------------------------
        # KPIs
        # ------------------------------------
        st.subheader("📊 KPIs")
        open_count = len(df[df["status"] == "Open"])
        closed_count = len(df[df["status"] == "Closed"])

        st.metric("Open incidents", open_count)
        st.metric("Closed incidents", closed_count)

        # ------------------------------------
        # SAFE TIME SERIES
        # ------------------------------------
        ts = df.copy()

        if "opened_at" not in ts.columns:
            st.warning("Some incidents are missing 'opened_at'. Using current time as fallback.")
            ts["opened_at"] = pd.Timestamp.utcnow()

        ts["opened_at"] = pd.to_datetime(ts["opened_at"], errors="coerce")
        ts["opened_at"] = ts["opened_at"].fillna(pd.Timestamp.utcnow())

        tsg = ts.groupby(ts["opened_at"].dt.date).size().reset_index(name="count")

        fig = px.line(tsg, x="opened_at", y="count", title="Incidents Over Time")
        st.plotly_chart(fig, use_container_width=True)

    else:
        st.info("No incidents found in database.")
