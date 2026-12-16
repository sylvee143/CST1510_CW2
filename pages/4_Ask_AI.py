"""pages/4_Ask_AI.py - Week 12: chat with an AI about your data."""

import os
import streamlit as st

from app_model.ai import AI_PROVIDER, ask_ai
from app_model.db import connect_database
from app_model.records import get_all_records
from app_model.session import require_login

require_login()

def find_api_key():
    """Look in environment variable first, then in .streamlit/secrets.toml."""
    key = os.environ.get("AI_API_KEY")
    if key:
        return key
    try:
        return st.secrets["AI_API_KEY"]
    except Exception:
        # no secrets file, or no such key
        return None

st.title("Ask AI about your data")
st.caption(f"Provider: {AI_PROVIDER}")

api_key = find_api_key()
if not api_key:
    st.info(
        "This page needs an API key.\n"
        "1. Get a free key from console.groq.com (or use an OpenAI key).\n"
        "2. Copy `.streamlit/secrets.toml.example` to `.streamlit/secrets.toml`.\n"
        "3. Paste your key in it, then restart the app."
    )
    st.stop()

conn = connect_database()
df = get_all_records(conn)
if df.empty:
    st.info("The database is empty. Run `python load_data.py` first.")
    st.stop()

if "latest_answer" not in st.session_state:
    st.session_state["latest_answer"] = ""

question = st.chat_input("Ask a question about the data")
if question:
    with st.spinner("Thinking..."):
        answer = ask_ai(question, df, api_key)
    st.session_state["latest_answer"] = answer

if st.session_state["latest_answer"]:
    st.write(st.session_state["latest_answer"])

if st.button("Clear"):
    st.session_state["latest_answer"] = ""
    st.rerun()