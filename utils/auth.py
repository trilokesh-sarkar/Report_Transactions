import os

import streamlit as st
from dotenv import load_dotenv


load_dotenv(dotenv_path=".env", override=False)


def _allowed_emails() -> set[str]:
    """Read the Google accounts permitted to use this private dashboard."""
    configured_emails = []

    try:
        app_config = st.secrets.get("finance_app", {})
        configured_emails = app_config.get("allowed_emails", [])
    except Exception:
        # Local development can also use ALLOWED_EMAILS in the ignored .env file.
        pass

    if isinstance(configured_emails, str):
        configured_emails = configured_emails.split(",")

    if not configured_emails:
        configured_emails = os.getenv("ALLOWED_EMAILS", "").split(",")

    return {str(email).strip().lower() for email in configured_emails if str(email).strip()}


def _oidc_is_configured() -> bool:
    try:
        auth_config = st.secrets.get("auth", {})
        required_values = (
            "redirect_uri",
            "cookie_secret",
            "client_id",
            "client_secret",
            "server_metadata_url",
        )
        return all(str(auth_config.get(key, "")).strip() for key in required_values)
    except Exception:
        return False


def require_google_login() -> None:
    """Require Google OIDC login and an explicitly allowlisted email."""
    if not _oidc_is_configured():
        st.error(
            "Google sign-in is not configured. Add the [auth] and [finance_app] "
            "settings from .streamlit/secrets.toml.example to your local or "
            "deployment secrets."
        )
        st.stop()

    if not st.user.is_logged_in:
        st.title("Private Finance Dashboard")
        st.write("Sign in with your authorized Google account to continue.")
        st.button("Sign in with Google", on_click=st.login, type="primary")
        st.stop()

    allowed_emails = _allowed_emails()
    user_email = str(st.user.get("email", "")).strip().lower()

    if not allowed_emails:
        st.error("No allowed Google account is configured. Add your email to allowed_emails.")
        st.stop()

    if user_email not in allowed_emails:
        st.error("This Google account is not authorized to use the dashboard.")
        st.button("Sign out", on_click=st.logout)
        st.stop()

    st.sidebar.button("Sign out", on_click=st.logout, key="google_sign_out")
