"""Streamlit entrypoint for the Breast Insights Group 3 research prototype."""
from pathlib import Path

import streamlit as st

from dashboard_bundle import build_dashboard

st.set_page_config(
    page_title="Breast Insights | FP DMV Group 3",
    page_icon="✚",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# The application remains a self-contained browser-local dashboard.
# Style only the Streamlit container, not the embedded dashboard.
st.html("""
<style>
[data-testid="stMainBlockContainer"], .block-container {
    max-width: 100% !important;
    padding: 0 !important;
}
[data-testid="stHeader"] { display: none; }
[data-testid="stVerticalBlock"] { gap: 0 !important; }
[data-testid="stAppViewContainer"] { background: #f5f8fa; }
iframe[title="st.iframe"] {
    width: 100% !important;
    height: calc(100dvh - 4px) !important;
    border: 0 !important;
}
</style>
""")

# Only trusted, repository-owned source files are embedded as HTML.
# User CSV files are processed by the JavaScript inside the component,
# not by Streamlit's Python server.
st.iframe(
    build_dashboard(Path(__file__).resolve().parent / "dashboard"),
    width="stretch",
    height=900,
)
