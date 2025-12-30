import streamlit as st
import requests

st.title("Returns & Warranty Intelligence")

prompt = st.text_input("Enter your request")

if st.button("Send"):
    resp = requests.post("http://localhost:8000/chat", params={"prompt": prompt})
    st.json(resp.json())
