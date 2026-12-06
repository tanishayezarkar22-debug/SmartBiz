import streamlit as st
import pandas as pd
import plotly.express as px
from utils.data_manager import get_dataset

st.title("💡 Business Insights")
df = get_dataset()
if df is None:
    st.warning("Please upload a dataset in Data Management first.")
    st.stop()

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
# 8. SMARTBIZ BUSINESS INSIGHTS
# ==========================================

st.divider()
st.title("🧠 SmartBiz Business Insights")

st.write(
    "Discover important business patterns and "
    "actionable recommendations."
)


if "Sales" in df.columns and "Profit" in df.columns:

    valid_data = df.copy()

    valid_data["Sales"] = pd.to_numeric(
        valid_data["Sales"],
        errors="coerce"
    )

    valid_data["Profit"] = pd.to_numeric(
        valid_data["Profit"],
        errors="coerce"
    )

    valid_data = valid_data.dropna(
        subset=["Sales", "Profit"]
    )

    if not valid_data.empty:

        total_sales = valid_data["Sales"].sum()
        total_profit = valid_data["Profit"].sum()

        st.subheader("💡 Key Business Findings")

        col1, col2 = st.columns(2)

        col1.metric(
            "Overall Sales",
            f"${total_sales:,.2f}"
        )

        col2.metric(
            "Overall Profit",
            f"${total_profit:,.2f}"
        )


        # Category Insights

        if "Category" in valid_data.columns:

            category_data = (
                valid_data.groupby("Category")
                [["Sales", "Profit"]]
                .sum()
            )

            best_sales_category = category_data["Sales"].idxmax()
            best_profit_category = category_data["Profit"].idxmax()
            worst_profit_category = category_data["Profit"].idxmin()

            st.markdown("### 🏆 Category Performance")

            st.success(
                f"Highest Sales: {best_sales_category} "
                f"(${category_data.loc[best_sales_category, 'Sales']:,.2f})"
            )

            st.info(
                f"Highest Profit: {best_profit_category} "
                f"(${category_data.loc[best_profit_category, 'Profit']:,.2f})"
            )

            if category_data.loc[worst_profit_category, "Profit"] < 0:

                st.warning(
                    f"Loss-making Category: {worst_profit_category}"
                )


        # Regional Insights

        if "Region" in valid_data.columns:

            region_data = (
                valid_data.groupby("Region")["Sales"]
                .sum()
                .sort_values(ascending=False)
            )

            st.markdown("### 🌍 Regional Performance")

            st.success(
                f"Top Region: {region_data.idxmax()} "
                f"with sales of ${region_data.max():,.2f}."
            )


        # Product Insights

        if "Product Name" in valid_data.columns:

            product_data = (
                valid_data.groupby("Product Name")["Profit"]
                .sum()
                .sort_values()
            )

            if not product_data.empty:

                st.markdown("### 📦 Product Performance")

                if product_data.min() < 0:

                    st.warning(
                        f"Lowest Profit Product: {product_data.idxmin()} "
                        f"(${product_data.min():,.2f})"
                    )

                st.success(
                    f"Most Profitable Product: {product_data.idxmax()} "
                    f"(${product_data.max():,.2f})"
                )


        # Discount Analysis

        if "Discount" in valid_data.columns:

            discount_data = valid_data.copy()

            discount_data["Discount"] = pd.to_numeric(
                discount_data["Discount"],
                errors="coerce"
            )

            discount_data = discount_data.dropna(
                subset=["Discount"]
            )

            if not discount_data.empty:

                discount_profit = (
                    discount_data.groupby("Discount")["Profit"]
                    .mean()
                    .reset_index()
                )

                st.markdown("### 🏷️ Discount Analysis")

                fig = px.line(
                    discount_profit,
                    x="Discount",
                    y="Profit",
                    markers=True,
                    title="Average Profit at Different Discount Levels"
                )

                st.plotly_chart(
                    fig,
                    use_container_width=True
                )


        # Recommendations

        st.subheader("🎯 SmartBiz Recommendations")

        if total_profit < 0:

            st.warning(
                "Overall business profit is negative. "
                "Review costs, pricing and discount strategies."
            )

        else:

            st.success(
                "Overall business profit is positive. "
                "Continue monitoring profitability."
            )

        if "Category" in valid_data.columns:

            if category_data.loc[worst_profit_category, "Profit"] < 0:

                st.warning(
                    f"Investigate costs and pricing in "
                    f"the {worst_profit_category} category."
                )

else:

    st.info(
        "Business-specific insights require Sales and Profit columns. "
        "General analysis is available for other datasets."
    )
