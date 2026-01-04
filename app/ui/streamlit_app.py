import time
import uuid
import requests
import streamlit as st
import os

# -----------------------------
# Config
# -----------------------------
API_BASE_URL = os.getenv("API_BASE_URL", "http://api:8000")

st.set_page_config(
    page_title="Returns Intelligence Platform",
    page_icon="📦",
    layout="centered",
)

st.title("📦 Returns Intelligence Platform")

# -----------------------------
# Session State
# -----------------------------
if "request_id" not in st.session_state:
    st.session_state.request_id = str(uuid.uuid4())

if "messages" not in st.session_state:
    st.session_state.messages = []

# -----------------------------
# Helper: API Call
# -----------------------------
def call_api(prompt: str):
    payload = {
        "prompt": prompt,
        "request_id": st.session_state.request_id,
    }

    for _ in range(10):  # retry up to ~10s
        try:
            resp = requests.post(
                f"{API_BASE_URL}/chat",
                params=payload,
                timeout=5,
            )
            return resp
        except requests.exceptions.ConnectionError:
            time.sleep(1)

    return None

# -----------------------------
# Render Chat History
# -----------------------------
for role, content in st.session_state.messages:
    with st.chat_message(role):
        st.write(content)

# -----------------------------
# Chat Input
# -----------------------------
prompt = st.chat_input("Ask anything about returns, reports, or forecasts...")

if prompt:
    # Show user message
    st.session_state.messages.append(("user", prompt))
    with st.chat_message("user"):
        st.write(prompt)

    # Call backend
    with st.chat_message("assistant"):
        with st.spinner("Thinking..."):
            resp = call_api(prompt)

        if resp is None:
            reply = "⚠️ Sorry, the system is temporarily unavailable."
        elif resp.status_code != 200:
            reply = "⚠️ Something went wrong. Please try again."
        else:
            data = resp.json()
            reply = data.get("message", "⚠️ No response received.")

        st.write(reply)
        st.session_state.messages.append(("assistant", reply))
