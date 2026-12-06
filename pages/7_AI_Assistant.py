import streamlit as st
import pandas as pd
import numpy as np
from google import genai
from utils.data_manager import get_dataset

st.title("✨ AI Business Assistant")
st.write("Ask questions about your dataset and get AI-powered business insights.")

df = get_dataset()
if df is None:
    st.warning("Please upload a dataset in Data Management first.")
    st.stop()

try:
    api_key = st.secrets["GEMINI_API_KEY"]
    client = genai.Client(api_key=api_key)
except Exception:
    st.error("Gemini API key not found. Add GEMINI_API_KEY to .streamlit/secrets.toml.")
    st.stop()

# Initialize chat history
if "smartbiz_chat_history" not in st.session_state:
    st.session_state.smartbiz_chat_history = []

# Display previous messages
for message in st.session_state.smartbiz_chat_history:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# Chat input
user_question = st.chat_input(
    "Ask something about your business data..."
)

if user_question:

    # Display and save user question
    st.session_state.smartbiz_chat_history.append(
        {"role": "user", "content": user_question}
    )

    # Prepare dataset information
    numeric_data = df.select_dtypes(include=np.number)

    if not numeric_data.empty:
        numeric_summary = numeric_data.agg(
            ["sum", "mean", "min", "max"]
        ).round(2).to_string()
    else:
        numeric_summary = "No numerical columns available."

    categorical_data = df.select_dtypes(
        include=["object", "category"]
    )

    categorical_summary = ""

    for column in categorical_data.columns[:5]:
        categorical_summary += (
            f"\n{column}:\n"
            + df[column].value_counts().head(8).to_string()
            + "\n"
        )

    dataset_sample = df.head(8).to_csv(index=False)

    dataset_context = f"""
    DATASET INFORMATION

    Total Rows: {len(df)}
    Total Columns: {len(df.columns)}
    Column Names: {list(df.columns)}

    NUMERICAL SUMMARY:
    {numeric_summary}

    CATEGORICAL SUMMARY:
    {categorical_summary}

    FIRST 8 ROWS:
    {dataset_sample}
    """

    # Include recent conversation
    previous_messages = "\n".join(
        [
            f"{message['role']}: {message['content']}"
            for message in st.session_state.smartbiz_chat_history[-6:]
        ]
    )

    prompt = f"""
    You are SmartBiz AI, a professional business data analyst.

    Answer questions using the provided dataset information.

    Give clear, simple and useful business insights.
    Use bullet points when appropriate.
    Do not invent numbers or facts.
    If the available information is insufficient, explain that.

    {dataset_context}

    CONVERSATION:
    {previous_messages}

    Answer the latest user question:
    {user_question}
    """

    # Generate AI response
    try:
        with st.spinner("SmartBiz AI is analysing your data..."):

            response = client.models.generate_content(
                model="gemini-3.5-flash-lite",
                contents=prompt
            )

            ai_answer = response.text

        st.session_state.smartbiz_chat_history.append(
            {"role": "assistant", "content": ai_answer}
        )

    except Exception as e:
        st.session_state.smartbiz_chat_history.append(
            {
                "role": "assistant",
                "content": f"Sorry, something went wrong: {e}"
            }
        )

    st.rerun()

# Clear conversation button
if st.session_state.smartbiz_chat_history:
    if st.button("Clear Chat"):
        st.session_state.smartbiz_chat_history = []
        st.rerun()
