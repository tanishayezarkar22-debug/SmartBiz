import streamlit as st
import pandas as pd
import plotly.express as px
from utils.data_manager import get_dataset

st.title("📊 Exploratory Data Analysis")
df = get_dataset()
if df is None:
    st.warning("Please upload a dataset in Data Management first.")
    st.stop()

# ==========================================
# 5. IDENTIFY COLUMN TYPES
# ==========================================

all_numeric_columns = df.select_dtypes(
    include="number"
).columns.tolist()

numeric_columns = []

for column in all_numeric_columns:

    column_name = (
        column.lower()
        .replace("_", " ")
        .replace("-", " ")
    )

    name_parts = column_name.split()

    if "id" not in name_parts and "identifier" not in name_parts:

        if column_name not in [
            "index",
            "postal code",
            "zip code"
        ]:
            numeric_columns.append(column)


categorical_columns = df.select_dtypes(
    include=["object", "category", "bool"]
).columns.tolist()


# ==========================================
# 6. BUSINESS ANALYTICS DASHBOARD
# ==========================================

st.divider()
st.title("📊 Business Analytics Dashboard")

if "Sales" in df.columns:

    total_sales = pd.to_numeric(
        df["Sales"],
        errors="coerce"
    ).sum()

    st.metric(
        "💰 Total Sales",
        f"${total_sales:,.2f}"
    )


if "Profit" in df.columns:

    total_profit = pd.to_numeric(
        df["Profit"],
        errors="coerce"
    ).sum()

    st.metric(
        "📈 Total Profit",
        f"${total_profit:,.2f}"
    )


if "Order ID" in df.columns:

    total_orders = df["Order ID"].nunique()

    st.metric(
        "🛒 Total Orders",
        total_orders
    )


# Sales by Category

if "Category" in df.columns and "Sales" in df.columns:

    st.subheader("Sales by Category")

    category_sales = df.copy()

    category_sales["Sales"] = pd.to_numeric(
        category_sales["Sales"],
        errors="coerce"
    )

    category_sales = (
        category_sales.groupby("Category")["Sales"]
        .sum()
        .reset_index()
    )

    fig = px.bar(
        category_sales,
        x="Category",
        y="Sales",
        title="Category-wise Sales"
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )


# Profit by Category

if "Category" in df.columns and "Profit" in df.columns:

    st.subheader("Profit by Category")

    category_profit = df.copy()

    category_profit["Profit"] = pd.to_numeric(
        category_profit["Profit"],
        errors="coerce"
    )

    category_profit = (
        category_profit.groupby("Category")["Profit"]
        .sum()
        .reset_index()
    )

    fig = px.bar(
        category_profit,
        x="Category",
        y="Profit",
        title="Category-wise Profit"
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )


# Sales by Region

if "Region" in df.columns and "Sales" in df.columns:

    st.subheader("Regional Sales Performance")

    region_sales = df.copy()

    region_sales["Sales"] = pd.to_numeric(
        region_sales["Sales"],
        errors="coerce"
    )

    region_sales = (
        region_sales.groupby("Region")["Sales"]
        .sum()
        .reset_index()
    )

    fig = px.bar(
        region_sales,
        x="Region",
        y="Sales",
        title="Sales by Region"
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )


# ==========================================
# 7. SMART AUTOMATIC DATA ANALYSIS
# ==========================================

st.divider()
st.title("🤖 Smart Automatic Data Analysis")

st.write(
    "SmartBiz automatically identifies numerical and "
    "categorical columns and generates visual insights."
)


# Numerical Analysis

st.subheader("📊 Numerical Analysis")

if numeric_columns:

    selected_column = st.selectbox(
        "Select a numerical column",
        numeric_columns,
        key="auto_numeric"
    )

    numeric_data = pd.to_numeric(
        df[selected_column],
        errors="coerce"
    ).dropna()

    col1, col2, col3 = st.columns(3)

    if not numeric_data.empty:

        col1.metric(
            "Average",
            f"{numeric_data.mean():,.2f}"
        )

        col2.metric(
            "Maximum",
            f"{numeric_data.max():,.2f}"
        )

        col3.metric(
            "Minimum",
            f"{numeric_data.min():,.2f}"
        )

        fig = px.histogram(
            numeric_data,
            x=selected_column,
            title=f"Distribution of {selected_column}",
            marginal="box"
        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )

else:
    st.info("No numerical columns found.")


# Categorical Analysis

st.subheader("📌 Categorical Analysis")

if categorical_columns:

    selected_category = st.selectbox(
        "Select a categorical column",
        categorical_columns,
        key="auto_category"
    )

    category_counts = (
        df[selected_category]
        .fillna("Missing")
        .astype(str)
        .value_counts()
        .head(10)
        .reset_index()
    )

    category_counts.columns = [
        "Category",
        "Count"
    ]

    fig = px.bar(
        category_counts,
        x="Category",
        y="Count",
        title=f"Top Values in {selected_category}",
        text="Count"
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )

    if not category_counts.empty:

        st.info(
            f"Most frequent value in {selected_category}: "
            f"{category_counts.iloc[0]['Category']}"
        )

else:
    st.info("No categorical columns found.")


# Correlation Analysis

st.subheader("🔗 Correlation Analysis")

if len(numeric_columns) >= 2:

    correlation = df[numeric_columns].corr()

    fig = px.imshow(
        correlation,
        text_auto=".2f",
        aspect="auto",
        title="Correlation Heatmap",
        color_continuous_scale="RdBu"
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )

else:
    st.info(
        "At least two numerical columns are required "
        "for correlation analysis."
    )


# Statistical Summary

st.subheader("📋 Statistical Summary")

if numeric_columns:

    st.dataframe(
        df[numeric_columns].describe().round(2),
        use_container_width=True
    )
