from pathlib import Path

import streamlit as st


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
