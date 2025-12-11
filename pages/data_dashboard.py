import streamlit as st
import pandas as pd
import plotly.express as px
from app.data import datasets
from app.services.csv_service import load_csv, save_csv

def data_dashboard():
    st.header("Data Science Dashboard")
    st.write("Dataset catalog, governance and CSV editor.")

    # Dataset CSV editor
    csv_name = 'datasets_metadata.csv'
    df = load_csv(csv_name)
    st.subheader("Datasets CSV Editor")
    edited = st.data_editor(df, num_rows='dynamic')
    if st.button("Save datasets CSV"):
        save_csv(edited, csv_name)
        st.success("Saved CSV to DATA folder.")

    # Show DB-backed datasets
    rows = datasets.list_all(limit=500)
    if rows:
        ddf = pd.DataFrame(rows)
        st.subheader("Datasets (from DB)")
        st.dataframe(ddf)

        # Safe KPI calculation
        if "size_bytes" not in ddf.columns:
            st.warning("Column 'size_bytes' does not exist — using 0 as fallback.")
            ddf["size_bytes"] = 0

        total_size = ddf["size_bytes"].sum()
        st.metric("Total storage (bytes)", int(total_size))

    else:
        st.info("No datasets in DB.")
