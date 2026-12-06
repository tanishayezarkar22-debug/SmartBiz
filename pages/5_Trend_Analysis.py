import streamlit as st
import pandas as pd
import plotly.express as px
from utils.data_manager import get_dataset, get_numeric_columns

st.title("📅 Trend Analysis")
df = get_dataset()
if df is None:
    st.warning("Please upload a dataset in Data Management first.")
    st.stop()

numeric_columns = get_numeric_columns(df)

# ==========================================
# 9. TIME-BASED TREND ANALYSIS
# ==========================================

st.divider()
st.title("📅 Time-Based Trend Analysis")

st.write(
    "Analyse how numerical values change over time."
)


# Identify date columns

date_columns = []

for column in df.columns:

    column_name = (
        column.lower()
        .replace("_", " ")
        .replace("-", " ")
    )

    name_parts = column_name.split()

    if pd.api.types.is_numeric_dtype(df[column]):
        continue

    if "id" in name_parts or "identifier" in name_parts:
        continue

    if column_name in ["index", "postal code", "zip code"]:
        continue

    parsed_dates = pd.to_datetime(
        df[column],
        format="mixed",
        errors="coerce"
    )

    if len(df) > 0 and parsed_dates.notna().mean() >= 0.7:
        date_columns.append(column)


if date_columns and numeric_columns:

    selected_date = st.selectbox(
        "Select a date column",
        date_columns,
        key="trend_date"
    )

    selected_metric = st.selectbox(
        "Select a metric to analyse",
        numeric_columns,
        key="trend_metric"
    )

    trend_df = df.copy()

    trend_df[selected_date] = pd.to_datetime(
        trend_df[selected_date],
        format="mixed",
        errors="coerce"
    )

    trend_df[selected_metric] = pd.to_numeric(
        trend_df[selected_metric],
        errors="coerce"
    )

    trend_df = trend_df.dropna(
        subset=[selected_date, selected_metric]
    )

    if not trend_df.empty:

        frequency = st.selectbox(
            "Select time frequency",
            ["Daily", "Monthly", "Yearly"],
            key="trend_frequency"
        )

        if frequency == "Daily":

            trend_df["Period"] = (
                trend_df[selected_date]
                .dt.to_period("D")
                .dt.to_timestamp()
            )

        elif frequency == "Monthly":

            trend_df["Period"] = (
                trend_df[selected_date]
                .dt.to_period("M")
                .dt.to_timestamp()
            )

        else:

            trend_df["Period"] = (
                trend_df[selected_date]
                .dt.to_period("Y")
                .dt.to_timestamp()
            )

        time_analysis = (
            trend_df.groupby("Period")[selected_metric]
            .sum()
            .reset_index()
            .sort_values("Period")
        )

        st.subheader(
            f"{frequency} {selected_metric} Trend"
        )

        fig = px.line(
            time_analysis,
            x="Period",
            y=selected_metric,
            markers=True,
            title=f"{selected_metric} Over Time"
        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )

        best_period = time_analysis.loc[
            time_analysis[selected_metric].idxmax()
        ]

        col1, col2 = st.columns(2)

        col1.metric(
            "Highest Performing Period",
            best_period["Period"].strftime("%b %Y")
        )

        col2.metric(
            "Highest Value",
            f"{best_period[selected_metric]:,.2f}"
        )

    else:

        st.warning(
            "No valid date and numerical values were found."
        )

elif not date_columns:

    st.info(
        "No suitable date column detected. "
        "Trend analysis requires date information."
    )

else:

    st.info(
        "No numerical columns available for trend analysis."
    )
