"""Open the retail dashboard in Streamlit with the same page as the HTML file.

From the project folder:
    streamlit run src/streamlit_app.py
"""

from pathlib import Path

import streamlit as st

ROOT = Path(__file__).resolve().parents[1]
HTML = ROOT / "outputs" / "retail_dashboard.html"

st.set_page_config(
    page_title="Online Retail II basket value",
    layout="wide",
    initial_sidebar_state="collapsed",
)

st.markdown(
    """
    <style>
      header[data-testid="stHeader"], footer, #MainMenu {display: none;}
      .stApp {background: #f4f7f8;}
      .block-container {padding: 0 !important; max-width: 100% !important;}
      div[data-testid="stHtml"] iframe {border: 0;}
    </style>
    """,
    unsafe_allow_html=True,
)

if not HTML.exists():
    st.error(f"Dashboard file not found: {HTML.name}")
    st.stop()

st.iframe(HTML.read_text(encoding="utf-8"), height=1600)
