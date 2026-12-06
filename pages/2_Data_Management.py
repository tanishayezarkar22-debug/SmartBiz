import streamlit as st
import pandas as pd
from utils.data_cleaning import clean_dataset
from utils.data_manager import get_dataset, set_dataset

st.title("📁 Data Management")
st.write("Upload, preview, clean and download your business dataset.")

uploaded_file = st.file_uploader(
    "Upload your CSV or Excel file",
    type=["csv", "xlsx"],
    key="smartbiz_dataset_upload"
)

if uploaded_file is not None:
    try:
        if uploaded_file.name.lower().endswith(".csv"):
            uploaded_df = pd.read_csv(uploaded_file, encoding="latin1")
        else:
            uploaded_df = pd.read_excel(uploaded_file)

        set_dataset(uploaded_df)
        st.success("Dataset uploaded successfully!")
    except Exception as e:
        st.error(f"Unable to read dataset: {e}")
        st.stop()

df = get_dataset()

if df is None:
    st.warning("Upload a dataset or make sure data/Sample - Superstore.csv exists.")
    st.stop()

if uploaded_file is None and "smartbiz_original_df" not in st.session_state:
    st.info("Viewing the Sample Superstore dataset.")

st.subheader("Dataset Overview")
c1, c2, c3 = st.columns(3)
c1.metric("Total Rows", f"{df.shape[0]:,}")
c2.metric("Total Columns", f"{df.shape[1]:,}")
c3.metric("Missing Values", f"{int(df.isnull().sum().sum()):,}")

st.subheader("Dataset Preview")
st.dataframe(df.head(10), use_container_width=True)

st.subheader("Column Information")
info = pd.DataFrame({
    "Column Name": df.columns,
    "Data Type": df.dtypes.astype(str).values,
    "Missing Values": df.isnull().sum().values
})
st.dataframe(info, use_container_width=True)

st.divider()
st.subheader("🧹 Automated Data Cleaning")

if st.button("Clean My Dataset"):
    try:
        cleaned_df, cleaning_report = clean_dataset(df)
        st.session_state["smartbiz_cleaned_df"] = cleaned_df
        st.success("Dataset cleaned successfully!")

        r1, r2, r3 = st.columns(3)
        r1.metric("Duplicates Removed", cleaning_report["Duplicates Removed"])
        r2.metric("Remaining Rows", cleaning_report["Remaining Rows"])
        r3.metric("Missing Values", cleaning_report["Missing Values"])
        df = cleaned_df
    except Exception as e:
        st.error(f"Cleaning failed: {e}")

if "smartbiz_cleaned_df" in st.session_state:
    df = st.session_state["smartbiz_cleaned_df"]
    st.success("SmartBiz is using your cleaned dataset.")
    st.subheader("Cleaned Dataset Preview")
    st.dataframe(df.head(10), use_container_width=True)

    csv = df.to_csv(index=False).encode("utf-8")
    st.download_button(
        "Download Cleaned Dataset",
        csv,
        "cleaned_dataset.csv",
        "text/csv"
    )
