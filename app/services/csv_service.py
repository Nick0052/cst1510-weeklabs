import pandas as pd
from pathlib import Path

# FIX: make DATA path absolute and correct relative to this file
# current file location: cw2cst1500/app/data/
# DATA folder location:  cw2cst1500/DATA/
DATA_DIR = (Path(__file__).resolve().parent.parent.parent / "DATA").resolve()


# ========== FILE LOAD & SAVE ==========
def load_csv(filename: str):
    """
    Load a CSV from the DATA directory.
    Returns an empty DataFrame if it does not exist.
    """
    file_path = DATA_DIR / filename

    if not file_path.exists():
        return pd.DataFrame()

    return pd.read_csv(file_path)


# Alias for backward compatibility
# (Some dashboards import read_csv instead of load_csv)
read_csv = load_csv


def save_csv(filename: str, df: pd.DataFrame):
    """
    Save a DataFrame to a CSV in the DATA directory.
    """
    file_path = DATA_DIR / filename
    df.to_csv(file_path, index=False)


# ========== CRUD OPERATIONS ==========
def append_row(filename: str, row_data: dict):
    df = load_csv(filename)
    df = pd.concat([df, pd.DataFrame([row_data])], ignore_index=True)
    save_csv(filename, df)


def update_row(filename: str, index: int, row_data: dict):
    df = load_csv(filename)
    for key, value in row_data.items():
        df.at[index, key] = value
    save_csv(filename, df)


def delete_row(filename: str, index: int):
    df = load_csv(filename)
    df = df.drop(index)
    df.reset_index(drop=True, inplace=True)
    save_csv(filename, df)


def replace_csv(filename: str, new_file_path: str):
    df = pd.read_csv(new_file_path)
    save_csv(filename, df)


def list_csv_files():
    """
    List available CSV files in the DATA folder.
    """
    if not DATA_DIR.exists():
        return []
    return [f.name for f in DATA_DIR.glob("*.csv")]
