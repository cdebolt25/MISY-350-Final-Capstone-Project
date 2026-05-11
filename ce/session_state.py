"""Streamlit session state helpers."""

import streamlit as st


def init_session() -> None:
    if "logged_in" not in st.session_state:
        st.session_state.logged_in = False
    if "user_id" not in st.session_state:
        st.session_state.user_id = None
    if "username" not in st.session_state:
        st.session_state.username = None
    if "role" not in st.session_state:
        st.session_state.role = None
    if "nav_page" not in st.session_state:
        st.session_state.nav_page = "home"


def go_home() -> None:
    """Return to the main landing view (avoids st.switch_page / MPA path bugs on Windows)."""
    st.session_state.nav_page = "home"
    st.rerun()


def logout() -> None:
    st.session_state.logged_in = False
    st.session_state.user_id = None
    st.session_state.username = None
    st.session_state.role = None
    st.session_state.nav_page = "home"
