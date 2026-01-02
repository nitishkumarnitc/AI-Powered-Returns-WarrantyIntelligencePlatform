import time
import requests
import streamlit as st
import os

API_BASE_URL = os.getenv("API_BASE_URL", "http://api:8000")

st.title("Returns Intelligence Platform")

prompt = st.text_input("Enter prompt")

def call_api(prompt: str):
    for _ in range(10):  # retry up to ~10s
        try:
            return requests.post(
                f"{API_BASE_URL}/chat",
                params={"prompt": prompt},
                timeout=3,
            )
        except requests.exceptions.ConnectionError:
            time.sleep(1)
    return None

if st.button("Send"):
    if not prompt:
        st.warning("Enter a prompt")
    else:
        with st.spinner("Calling API..."):
            resp = call_api(prompt)

        if resp is None:
            st.error("API not reachable")
        elif resp.status_code != 200:
            st.error(resp.text)
        else:
            st.json(resp.json())
