"""Shared Streamlit layout helpers (Phase 2 UX)."""

from __future__ import annotations

import streamlit as st

from ce.session_state import go_home, init_session


def page_guard(require_role: str | None = None) -> bool:
    """
    Returns True if the user may view this page.
    If require_role is set, user must be logged in with that role.
    """
    init_session()
    if not st.session_state.logged_in:
        st.warning("Please sign in from **Home**.")
        if st.button("🏠 Go to Home", key="guard_home_login"):
            go_home()
        st.stop()
        return False
    if require_role and st.session_state.role != require_role:
        st.error("You do not have access to this page.")
        if st.button("🏠 Go to Home", key="guard_home_role"):
            go_home()
        st.stop()
        return False
    return True


def sidebar_account(store_label: str = "") -> None:
    """Optional extra sidebar block when a view is shown standalone (legacy). Prefer app.py sidebar."""
    with st.sidebar:
        if store_label:
            st.caption(store_label)
        if st.session_state.logged_in and st.button("🏠 Home", use_container_width=True, key="sidebar_home_legacy"):
            go_home()


def hero(title: str, subtitle: str) -> None:
    from ce.theme import hero_banner

    hero_banner(
        title,
        subtitle,
        tagline="Phase 2 · JSON · validation · assistant",
    )
