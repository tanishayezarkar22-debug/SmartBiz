import os
import pandas as pd
import streamlit as st


def set_dataset(df):
    """Store a newly uploaded dataset and clear any previous cleaned copy."""
    st.session_state["smartbiz_original_df"] = df.copy()
    st.session_state.pop("smartbiz_cleaned_df", None)


def get_dataset():
    """Return the cleaned dataset, uploaded dataset, or bundled sample dataset."""
    if "smartbiz_cleaned_df" in st.session_state:
        return st.session_state["smartbiz_cleaned_df"]

    if "smartbiz_original_df" in st.session_state:
        return st.session_state["smartbiz_original_df"]

    sample_path = os.path.join("data", "Sample - Superstore.csv")
    if os.path.exists(sample_path):
        try:
            df = pd.read_csv(sample_path, encoding="latin1")
            st.session_state["smartbiz_original_df"] = df
            return df
        except Exception:
            return None

    return None


def get_numeric_columns(df):
    all_numeric_columns = df.select_dtypes(include="number").columns.tolist()
    numeric_columns = []

    for column in all_numeric_columns:
        column_name = column.lower().replace("_", " ").replace("-", " ")
        name_parts = column_name.split()

        if "id" not in name_parts and "identifier" not in name_parts:
            if column_name not in ["index", "postal code", "zip code"]:
                numeric_columns.append(column)

    return numeric_columns


def get_date_columns(df):
    date_columns = []

    for column in df.columns:
        column_name = column.lower().replace("_", " ").replace("-", " ")
        name_parts = column_name.split()

        if pd.api.types.is_numeric_dtype(df[column]):
            continue
        if "id" in name_parts or "identifier" in name_parts:
            continue
        if column_name in ["index", "postal code", "zip code"]:
            continue

        parsed_dates = pd.to_datetime(df[column], format="mixed", errors="coerce")
        if len(df) > 0 and parsed_dates.notna().mean() >= 0.7:
            date_columns.append(column)

    return date_columns
