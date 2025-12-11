import streamlit as st
import pandas as pd
import plotly.express as px
from app.data import tickets

def it_dashboard():
    st.header("IT Operations Dashboard")
    st.write("Ticket list, stages and performance KPIs.")

    # Create ticket form
    with st.expander("Create Ticket"):
        with st.form("create_ticket"):
            ticket_id = st.text_input("Ticket ID")
            subject = st.text_input("Subject")
            priority = st.selectbox("Priority", [1,2,3,4,5])
            assigned_staff = st.text_input("Assigned Staff")
            submitted = st.form_submit_button("Create Ticket")
            if submitted:
                rec = dict(ticket_id=ticket_id, subject=subject, status='Open',
                           priority=priority, opened_at=pd.Timestamp.utcnow().isoformat(),
                           assigned_staff=assigned_staff, current_stage='New')
                tickets.insert(rec)
                st.success("Ticket created")

    rows = tickets.list_all(limit=500)
    if rows:
        df = pd.DataFrame(rows)
        st.subheader("Tickets")
        edited = st.data_editor(df, num_rows="dynamic")

        if st.button("Save Tickets"):
            for _, r in edited.iterrows():
                updates = {
                    'subject': r.get('subject'),
                    'status': r.get('status'),
                    'priority': r.get('priority'),
                    'assigned_staff': r.get('assigned_staff'),
                    'current_stage': r.get('current_stage'),
                    'resolution_time_minutes': r.get('resolution_time_minutes')
                }
                tickets.update(r['ticket_id'], updates)
            st.success("Saved tickets")

        # KPI
        resolved = df[df['status']=='Closed']
        avg_res = resolved['resolution_time_minutes'].dropna().mean() if not resolved.empty else None
        st.metric("Average resolution (min)", f"{avg_res:.1f}" if avg_res else "N/A")
    else:
        st.info("No tickets found.")
