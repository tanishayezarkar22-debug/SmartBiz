import streamlit as st
from utils.data_manager import get_dataset

st.title("Welcome to SmartBiz")
st.markdown("### Your Intelligent Business Analytics Platform")
st.write(
    "Transform your business data into meaningful insights, discover trends, "
    "and make smarter business decisions."
)

df = get_dataset()

if df is not None:
    st.success("Your dataset is ready. Use the navigation menu to explore SmartBiz.")
    total_rows, total_columns = df.shape
    missing_values = int(df.isnull().sum().sum())

    c1, c2, c3 = st.columns(3)
    c1.metric("Total Rows", f"{total_rows:,}")
    c2.metric("Total Columns", f"{total_columns:,}")
    c3.metric("Missing Values", f"{missing_values:,}")

    if "Sales" in df.columns:
        sales = __import__("pandas").to_numeric(df["Sales"], errors="coerce").sum()
        c4, c5, c6 = st.columns(3)
        c4.metric("Total Sales", f"${sales:,.2f}")
        if "Profit" in df.columns:
            profit = __import__("pandas").to_numeric(df["Profit"], errors="coerce").sum()
            c5.metric("Total Profit", f"${profit:,.2f}")
        if "Order ID" in df.columns:
            c6.metric("Total Orders", f"{df['Order ID'].nunique():,}")
else:
    st.info("Go to Data Management to upload a CSV or Excel dataset.")

st.divider()
st.subheader("Explore SmartBiz")

cards = [
    ("📁 Data Management", "Upload, preview, clean and download datasets."),
    ("📊 Exploratory Data Analysis", "Explore distributions, statistics and relationships."),
    ("💡 Business Insights", "Understand sales, profit, categories and regions."),
    ("📅 Trend Analysis", "Explore daily, monthly and yearly trends."),
    ("🤖 Sales Forecasting", "Train a Random Forest model and forecast the next month."),
    ("✨ AI Business Assistant", "Ask questions about your dataset using Gemini AI.")
]

for row_start in range(0, len(cards), 3):
    cols = st.columns(3)
    for col, (heading, description) in zip(cols, cards[row_start:row_start + 3]):
        with col:
            st.markdown(f"#### {heading}")
            st.write(description)

st.divider()
st.caption("SmartBiz | Turning Data into Business Decisions")
