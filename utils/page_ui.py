from pathlib import Path

import streamlit as st
from dotenv import load_dotenv

from utils.auth import require_password


APP_ROOT = Path(__file__).resolve().parents[1]
STYLESHEET = APP_ROOT / ".streamlit" / "styles.css"


PAGES = (
    ("app.py", "Overview", "🏠"),
    ("pages/KPI_Dashboard.py", "KPI Dashboard", "📊"),
    ("pages/Spending_Insights.py", "Spending Insights", "💸"),
    ("pages/Monthly_Deep_Dive.py", "Monthly Spend Summary", "🗓️"),
    ("pages/Behavior_Analysis.py", "Behavior Analysis", "🧭"),
    ("pages/Forecasting.py", "Forecasting", "📈"),
    ("pages/EMI_Analysis.py", "EMI Analysis", "🏦"),
)


def load_shared_css():
    if STYLESHEET.exists():
        st.markdown(
            f"<style>{STYLESHEET.read_text(encoding='utf-8')}</style>",
            unsafe_allow_html=True,
        )


def render_page_navigation():
    st.sidebar.markdown("### Pages")
    for path, label, icon in PAGES:
        st.sidebar.page_link(path, label=label, icon=icon)


def setup_page(page_title, page_icon=None, layout="wide"):
    """Apply the shared Streamlit page configuration and access controls."""
    load_dotenv(dotenv_path=APP_ROOT / ".env", override=False)
    st.set_page_config(page_title=page_title, page_icon=page_icon, layout=layout)
    require_password()
    load_shared_css()
    render_page_navigation()
