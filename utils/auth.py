"""Password authentication with optional 24-hour remembered-device sessions."""

import hashlib
import hmac
import os
import secrets
import sqlite3
import time
from contextlib import closing
from datetime import datetime, timezone
from pathlib import Path

import extra_streamlit_components as stx
import streamlit as st
from dotenv import load_dotenv


load_dotenv(dotenv_path=".env", override=False)

COOKIE_NAME = "finance_device_session"
SESSION_TTL_SECONDS = 24 * 60 * 60
SESSION_DB_PATH = Path(__file__).resolve().parents[1] / ".device_sessions.sqlite3"


def _setting(name: str) -> str:
    try:
        value = st.secrets.get(name)
    except Exception:
        value = None
    return str(value or os.getenv(name, "")).strip()


def _db_connection():
    connection = sqlite3.connect(SESSION_DB_PATH, timeout=10)
    connection.execute(
        """
        CREATE TABLE IF NOT EXISTS remembered_device_sessions (
            token_hash TEXT PRIMARY KEY,
            password_fingerprint TEXT NOT NULL,
            expires_at REAL NOT NULL
        )
        """
    )
    connection.execute(
        "DELETE FROM remembered_device_sessions WHERE expires_at <= ?",
        (time.time(),),
    )
    return connection


def _digest(value: str, secret: str) -> str:
    return hmac.new(secret.encode("utf-8"), value.encode("utf-8"), hashlib.sha256).hexdigest()


def _issue_device_session(password: str, secret: str) -> tuple[str, float]:
    token = secrets.token_urlsafe(32)
    expires_at = time.time() + SESSION_TTL_SECONDS
    token_hash = _digest(token, secret)
    password_fingerprint = _digest(f"password:{password}", secret)

    with closing(_db_connection()) as connection:
        with connection:
            connection.execute(
                """
                INSERT INTO remembered_device_sessions
                    (token_hash, password_fingerprint, expires_at)
                VALUES (?, ?, ?)
                """,
                (token_hash, password_fingerprint, expires_at),
            )

    return token, expires_at


def _validate_device_session(token: str, password: str, secret: str) -> tuple[str, float] | None:
    token_hash = _digest(token, secret)
    expected_password_fingerprint = _digest(f"password:{password}", secret)
    with closing(_db_connection()) as connection:
        with connection:
            row = connection.execute(
                """
                SELECT password_fingerprint, expires_at
                FROM remembered_device_sessions
                WHERE token_hash = ?
                """,
                (token_hash,),
            ).fetchone()

            if row is None:
                return None

            password_fingerprint, expires_at = row
            if expires_at <= time.time() or not hmac.compare_digest(
                password_fingerprint, expected_password_fingerprint
            ):
                connection.execute(
                    "DELETE FROM remembered_device_sessions WHERE token_hash = ?",
                    (token_hash,),
                )
                return None

    return token_hash, float(expires_at)


def _revoke_device_session(token_hash: str | None) -> None:
    if not token_hash:
        return
    with closing(_db_connection()) as connection:
        with connection:
            connection.execute(
                "DELETE FROM remembered_device_sessions WHERE token_hash = ?",
                (token_hash,),
            )


def _clear_login_state() -> None:
    for key in (
        "finance_authenticated",
        "finance_auth_expires_at",
        "finance_device_token_hash",
    ):
        st.session_state.pop(key, None)


def _render_sign_out(cookie_manager, remembered_token: str | None) -> None:
    if st.sidebar.button("Sign out", key="finance_password_sign_out"):
        _revoke_device_session(st.session_state.get("finance_device_token_hash"))
        if remembered_token:
            cookie_manager.delete(COOKIE_NAME, key="finance_device_cookie_delete")
        _clear_login_state()
        st.rerun()


def require_password() -> None:
    """Require APP_PASSWORD, optionally remembering this browser for 24 hours."""
    app_password = _setting("APP_PASSWORD")
    if not app_password:
        st.error("APP_PASSWORD is not configured in .env or Streamlit secrets.")
        st.stop()

    session_secret = _setting("APP_SESSION_SECRET")
    cookie_manager = stx.CookieManager(key="finance_device_cookie_manager")
    remembered_token = cookie_manager.get(COOKIE_NAME)

    # Revalidate remembered sessions on each run so sign-out and expiry take effect.
    if session_secret and remembered_token:
        valid_session = _validate_device_session(remembered_token, app_password, session_secret)
        if valid_session:
            token_hash, expires_at = valid_session
            st.session_state["finance_authenticated"] = True
            st.session_state["finance_auth_expires_at"] = expires_at
            st.session_state["finance_device_token_hash"] = token_hash
        else:
            cookie_manager.delete(COOKIE_NAME, key="finance_device_cookie_expired")
            remembered_token = None
            _clear_login_state()

    auth_expires_at = st.session_state.get("finance_auth_expires_at")
    if st.session_state.get("finance_authenticated") and auth_expires_at:
        if auth_expires_at <= time.time():
            _revoke_device_session(st.session_state.get("finance_device_token_hash"))
            if remembered_token:
                cookie_manager.delete(COOKIE_NAME, key="finance_device_cookie_expired")
            _clear_login_state()

    if st.session_state.get("finance_authenticated"):
        _render_sign_out(cookie_manager, remembered_token)
        return

    st.sidebar.markdown("### Sign in")
    with st.sidebar.form("finance_password_login"):
        entered_password = st.text_input("Access password", type="password")
        remember_device = st.checkbox(
            "Remember this device for 24 hours",
            value=bool(session_secret),
            disabled=not bool(session_secret),
            help="Set APP_SESSION_SECRET in deployment secrets to enable this option.",
        )
        submitted = st.form_submit_button("Sign in", use_container_width=True)

    if submitted:
        if not hmac.compare_digest(entered_password, app_password):
            st.sidebar.error("Incorrect password.")
        else:
            st.session_state["finance_authenticated"] = True
            expires_at = time.time() + SESSION_TTL_SECONDS
            st.session_state["finance_auth_expires_at"] = expires_at

            if remember_device:
                token, expires_at = _issue_device_session(app_password, session_secret)
                token_hash = _digest(token, session_secret)
                st.session_state["finance_device_token_hash"] = token_hash
                try:
                    secure_cookie = str(st.context.url).startswith("https://")
                except Exception:
                    secure_cookie = False
                cookie_manager.set(
                    COOKIE_NAME,
                    token,
                    key="finance_device_cookie_set",
                    expires_at=datetime.fromtimestamp(expires_at, tz=timezone.utc),
                    path="/",
                    secure=secure_cookie,
                    same_site="lax",
                )
                st.session_state["finance_auth_expires_at"] = expires_at
            else:
                st.session_state.pop("finance_device_token_hash", None)

    if not st.session_state.get("finance_authenticated"):
        st.stop()

    _render_sign_out(cookie_manager, remembered_token)
