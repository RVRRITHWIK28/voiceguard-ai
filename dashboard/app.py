import os
import requests
import pandas as pd
import streamlit as st

API = os.getenv("VOICEGUARD_API_URL", "http://localhost:8000")
st.set_page_config(page_title="VoiceGuard AI", page_icon="🛡️", layout="wide")
st.title("🛡️ VoiceGuard AI")
st.caption("Safety and policy audit console for autonomous voice-agent interactions")

try:
    rows = requests.get(f"{API}/audits", params={"limit": 500}, timeout=5).json()
except Exception as exc:
    st.error(f"Cannot reach API at {API}. Start FastAPI first. Details: {exc}")
    st.stop()

df = pd.DataFrame(rows)
if df.empty:
    st.info("No audits yet. Submit a call using the API documentation at /docs.")
else:
    total = len(df)
    passed = int((df["status"] == "pass").sum())
    failed = int((df["status"] == "fail").sum())
    review = int((df["status"] == "review").sum())
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Audited calls", total)
    c2.metric("Passed", passed)
    c3.metric("Failed", failed)
    c4.metric("Needs review", review)
    st.subheader("Audit outcomes")
    st.bar_chart(df["status"].value_counts())
    st.subheader("Recent calls")
    st.dataframe(df, use_container_width=True, hide_index=True)
    selected = st.selectbox("Inspect call", df["call_id"].tolist())
    detail = requests.get(f"{API}/audits/{selected}", timeout=5).json()
    st.json(detail)
