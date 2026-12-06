import streamlit as st

st.set_page_config(
    page_title="SmartBiz",
    page_icon="📊",
    layout="wide"
)

# Apply the SmartBiz White + Rose Gold theme.
try:
    with open("assets/style.css", "r", encoding="utf-8") as css_file:
        st.markdown(f"<style>{css_file.read()}</style>", unsafe_allow_html=True)
except FileNotFoundError:
    pass

dashboard = st.Page("pages/1_Dashboard.py", title="Dashboard", icon="🏠", default=True)
data_management = st.Page("pages/2_Data_Management.py", title="Data Management", icon="📁")
eda = st.Page("pages/3_Exploratory_Analysis.py", title="Exploratory Data Analysis", icon="📊")
business = st.Page("pages/4_Business_Insights.py", title="Business Insights", icon="💡")
trends = st.Page("pages/5_Trend_Analysis.py", title="Trend Analysis", icon="📅")
forecast = st.Page("pages/6_Sales_Forecasting.py", title="Sales Forecasting", icon="🤖")
assistant = st.Page("pages/7_AI_Assistant.py", title="AI Business Assistant", icon="✨")

navigation = st.navigation([
    dashboard,
    data_management,
    eda,
    business,
    trends,
    forecast,
    assistant
])

navigation.run()
