import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error, mean_squared_error
from utils.data_manager import get_dataset, get_numeric_columns, get_date_columns

st.title("🤖 Sales Forecasting")
df = get_dataset()
if df is None:
    st.warning("Please upload a dataset in Data Management first.")
    st.stop()

numeric_columns = get_numeric_columns(df)
date_columns = get_date_columns(df)

# ==========================================
# 10. MACHINE LEARNING FORECASTING
# ==========================================

st.divider()
st.title("🤖 Machine Learning & Sales Forecasting")

st.write(
    "Use Random Forest Regression to predict future values "
    "from historical monthly data."
)


if date_columns and numeric_columns:

    forecast_date = st.selectbox(
        "Select date column for forecasting",
        date_columns,
        key="forecast_date"
    )

    forecast_target = st.selectbox(
        "Select numerical value to predict",
        numeric_columns,
        key="forecast_target"
    )

    forecast_df = df[
        [forecast_date, forecast_target]
    ].copy()

    forecast_df[forecast_date] = pd.to_datetime(
        forecast_df[forecast_date],
        format="mixed",
        errors="coerce"
    )

    forecast_df[forecast_target] = pd.to_numeric(
        forecast_df[forecast_target],
        errors="coerce"
    )

    forecast_df = forecast_df.dropna(
        subset=[forecast_date, forecast_target]
    )

    if not forecast_df.empty:

        # Aggregate monthly values

        forecast_df["Period"] = (
            forecast_df[forecast_date]
            .dt.to_period("M")
            .dt.to_timestamp()
        )

        monthly_data = (
            forecast_df.groupby("Period")[forecast_target]
            .sum()
            .sort_index()
        )

        monthly_data = monthly_data.asfreq("MS", fill_value=0)

        if len(monthly_data) >= 12:

            model_df = pd.DataFrame({
                "Date": monthly_data.index,
                "Value": monthly_data.values
            })

            model_df["Month"] = model_df["Date"].dt.month
            model_df["Year"] = model_df["Date"].dt.year

            model_df["Lag_1"] = model_df["Value"].shift(1)
            model_df["Lag_2"] = model_df["Value"].shift(2)
            model_df["Lag_3"] = model_df["Value"].shift(3)

            model_df = model_df.dropna().reset_index(drop=True)

            features = [
                "Month",
                "Year",
                "Lag_1",
                "Lag_2",
                "Lag_3"
            ]

            X = model_df[features]
            y = model_df["Value"]

            split_index = int(len(model_df) * 0.8)

            X_train = X.iloc[:split_index]
            X_test = X.iloc[split_index:]

            y_train = y.iloc[:split_index]
            y_test = y.iloc[split_index:]

            if len(X_train) >= 3 and len(X_test) >= 1:

                model = RandomForestRegressor(
                    n_estimators=200,
                    random_state=42
                )

                model.fit(X_train, y_train)

                predictions = model.predict(X_test)

                mae = mean_absolute_error(
                    y_test,
                    predictions
                )

                rmse = np.sqrt(
                    mean_squared_error(
                        y_test,
                        predictions
                    )
                )

                total_actual = np.abs(y_test).sum()

                wape = (
                    np.abs(y_test.values - predictions).sum()
                    / total_actual * 100
                    if total_actual != 0
                    else np.nan
                )

                st.subheader("📊 Model Performance")

                col1, col2, col3 = st.columns(3)

                col1.metric("MAE", f"{mae:,.2f}")
                col2.metric("RMSE", f"{rmse:,.2f}")

                col3.metric(
                    "WAPE",
                    f"{wape:.2f}%" if not np.isnan(wape) else "N/A"
                )

                # Actual vs Predicted

                comparison = pd.DataFrame({
                    "Date": model_df["Date"].iloc[split_index:].values,
                    "Actual": y_test.values,
                    "Predicted": predictions
                })

                st.subheader("📈 Actual vs Predicted")

                fig = px.line(
                    comparison,
                    x="Date",
                    y=["Actual", "Predicted"],
                    markers=True,
                    title="Actual vs Predicted Values"
                )

                st.plotly_chart(
                    fig,
                    use_container_width=True
                )

                st.dataframe(
                    comparison,
                    use_container_width=True
                )

                # Future Prediction

                st.subheader("🔮 Next Month Forecast")

                latest_date = monthly_data.index[-1]

                future_date = (
                    latest_date + pd.DateOffset(months=1)
                )

                history = monthly_data.tolist()

                future_features = pd.DataFrame([{
                    "Month": future_date.month,
                    "Year": future_date.year,
                    "Lag_1": history[-1],
                    "Lag_2": history[-2],
                    "Lag_3": history[-3]
                }])

                # Train final model on all available observations

                final_model = RandomForestRegressor(
                    n_estimators=200,
                    random_state=42
                )

                final_model.fit(X, y)

                future_prediction = final_model.predict(
                    future_features[features]
                )[0]

                st.metric(
                    f"Predicted {forecast_target}",
                    f"{future_prediction:,.2f}"
                )

                st.caption(
                    "Experimental one-month forecast based on historical "
                    "data. Actual results may differ."
                )

            else:

                st.warning(
                    "Not enough training and testing observations."
                )

        else:

            st.warning(
                "At least 12 monthly observations are required "
                "for this forecasting model."
            )

    else:

        st.warning(
            "No valid date and numerical values were found."
        )

else:

    st.info(
        "Forecasting requires a suitable date column "
        "and numerical column."
    )
