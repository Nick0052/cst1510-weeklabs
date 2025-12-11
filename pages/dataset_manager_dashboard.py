import streamlit as st
import pandas as pd
from main import protected_page
from app.services.csv_service import (
    read_csv, append_row, update_row, delete_row, replace_csv
)

CSV_PATH = "DATA/datasets_metadata.csv"

def dataset_manager_dashboard():
    # Only dataset managers can access this new editing tool
    protected_page(["dataset_manager"])

    st.title("Dataset Manager Control Panel")
    st.write("Add, edit, delete, and manage dataset metadata.")

    # 
    # Load CSV
    # 
    df = read_csv(CSV_PATH)

    st.subheader("Current Dataset Metadata")
    st.dataframe(df)

    # 
    # Add a new row
    # 
    st.subheader("Add New Dataset Entry")

    new_data = {}
    for col in df.columns:
        new_data[col] = st.text_input(f"Enter {col}", key=f"add_{col}")

    if st.button("Add Row"):
        if any(v == "" for v in new_data.values()):
            st.error("Please fill out all fields before adding.")
        else:
            append_row(CSV_PATH, new_data)
            st.success("New dataset entry added!")
            st.rerun()

    # 
    # Edit row
    # 
    st.subheader("Edit Existing Entry")

    if not df.empty:
        index_to_edit = st.number_input(
            "Select the row index to edit",
            min_value=0,
            max_value=len(df) - 1,
            step=1
        )

        updated_data = {}
        for col in df.columns:
            updated_data[col] = st.text_input(
                f"Edit {col}",
                value=str(df.at[index_to_edit, col]),
                key=f"edit_{col}"
            )

        if st.button("Save Changes"):
            update_row(CSV_PATH, index_to_edit, updated_data)
            st.success("Row updated successfully!")
            st.rerun()

    # 
    # Delete row
    # 
    st.subheader("Delete Dataset Entry")

    if not df.empty:
        index_to_delete = st.number_input(
            "Row index to delete",
            min_value=0,
            max_value=len(df) - 1,
            step=1,
            key="delete_index"
        )

        if st.button("Delete Row"):
            delete_row(CSV_PATH, index_to_delete)
            st.success("Row deleted.")
            st.rerun()

    # Upload new CSV
    # 
    st.subheader("Upload Replacement CSV")

    uploaded_file = st.file_uploader("Upload CSV to replace metadata", type=["csv"])

    if uploaded_file is not None:
        if st.button("Replace Entire Dataset"):
            replace_csv(CSV_PATH, uploaded_file)
            st.success("CSV replaced successfully!")
            st.rerun()

    # 
    # Download CSV
    # 
    st.subheader("Download Current CSV")

    csv_bytes = df.to_csv(index=False).encode("utf-8")

    st.download_button(
        label="Download CSV",
        data=csv_bytes,
        file_name="datasets_metadata_export.csv",
        mime="text/csv"
    )
