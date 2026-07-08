"""Session-aware Supabase auth. Streamlit reruns the whole script on every
interaction, so we keep tokens in st.session_state and re-attach them to a
fresh client each rerun rather than caching one client across users.
"""
import streamlit as st
from supabase import Client

from db import get_client

SESSION_KEYS = ("access_token", "refresh_token", "user_id", "user_email")


def is_logged_in() -> bool:
    return "access_token" in st.session_state


def sign_in(email: str, password: str) -> str | None:
    """Attempts sign-in. Returns an error message on failure, None on success."""
    client = get_client()
    try:
        result = client.auth.sign_in_with_password({"email": email, "password": password})
    except Exception as exc:
        return str(exc)

    if result.session is None or result.user is None:
        return "Login failed: no session returned."

    st.session_state.access_token = result.session.access_token
    st.session_state.refresh_token = result.session.refresh_token
    st.session_state.user_id = result.user.id
    st.session_state.user_email = result.user.email
    return None


def sign_out() -> None:
    for key in SESSION_KEYS:
        st.session_state.pop(key, None)


def get_authenticated_client() -> Client:
    """Returns a Supabase client with the current user's session applied.

    Raises RuntimeError if called while logged out — callers should gate on
    is_logged_in() first.
    """
    if not is_logged_in():
        raise RuntimeError("get_authenticated_client() called with no active session")

    client = get_client()
    client.auth.set_session(st.session_state.access_token, st.session_state.refresh_token)
    return client
