"""
Community Exchange — Phase 2 (Final Project)
Single entrypoint: session-state navigation between Home, role hubs, and Resource Assistant.
(Avoids st.switch_page + pages/ MPA, which breaks on some Windows paths.)
"""

from __future__ import annotations

import streamlit as st

from ce.auth_service import AuthService
from ce.layout import hero, page_guard
from ce.session_state import init_session, logout
from ce.store import AppStore
from ce.theme import inject_global_styles
from ce.views_ai import render_ai_page
from ce.views_architect import render_architect_dashboard
from ce.views_collaborator import render_collaborator_dashboard

st.set_page_config(
    page_title="Community Exchange",
    page_icon="🤝",
    layout="wide",
    initial_sidebar_state="expanded",
)

inject_global_styles()
init_session()
store = AppStore.load()
auth = AuthService(store)

with st.sidebar:
    st.markdown(
        '<p style="margin:0 0 4px 0;font-size:1.2rem;font-weight:800;color:#0f766e;letter-spacing:-0.02em;">Community Exchange</p>',
        unsafe_allow_html=True,
    )
    st.caption("Teal · warm sand · grassroots events")
    st.divider()
    if st.session_state.logged_in:
        st.markdown(f"**{st.session_state.username}**")
        st.caption(f"Role: `{st.session_state.role}`")
        st.divider()
        st.markdown("**Views**")
        if st.button("🏠 Home", use_container_width=True, key="nav_home"):
            st.session_state.nav_page = "home"
            st.rerun()
        if st.session_state.role == "architect":
            if st.button("🛠️ Event Architect hub", use_container_width=True, key="nav_arch"):
                st.session_state.nav_page = "architect"
                st.rerun()
        if st.session_state.role == "collaborator":
            if st.button("🎫 Collaborator hub", use_container_width=True, key="nav_collab"):
                st.session_state.nav_page = "collaborator"
                st.rerun()
        if st.button("🤖 Resource Assistant", use_container_width=True, key="nav_ai"):
            st.session_state.nav_page = "ai"
            st.rerun()
        st.divider()
        if st.button("Log out", type="primary", use_container_width=True):
            logout()
            st.rerun()
    else:
        st.info("Sign in on Home to unlock dashboards.")

if not st.session_state.logged_in:
    hero(
        "Community Exchange",
        "Grassroots micro-events where admission is a **concrete contribution** to the host’s needs list.",
    )
    with st.container(border=True):
        st.markdown("### Welcome")
        st.markdown(
            "Thanks for stopping by. **Community Exchange** helps neighbors run small events—workshops, "
            "study groups, meetups—without a big budget: hosts list what they need, and attendees **claim** "
            "items to pitch in and receive a digital entry pass. "
            "**Register** for a new account or **log in** below to get started."
        )
    c1, c2 = st.columns(2, gap="large")
    with c1:
        st.markdown("### Register")
        with st.container(border=True):
            with st.form("register_form"):
                uname = st.text_input("Username", help="3–30 chars: letters, numbers, underscore.", key="reg_u")
                pw = st.text_input("Password", type="password", help="≥8 chars with at least one letter and one number.", key="reg_p")
                pw2 = st.text_input("Confirm password", type="password", key="reg_p2")
                role = st.selectbox(
                    "Role",
                    ["collaborator", "architect"],
                    format_func=lambda r: "Collaborator (attendee)" if r == "collaborator" else "Event Architect (admin)",
                    key="reg_role",
                )
                submitted = st.form_submit_button("Create account", type="primary", use_container_width=True)
            if submitted:
                ok, msg = auth.register(uname, pw, pw2, role)
                if ok:
                    st.success(msg + " Use **Log in** on the right.")
                else:
                    st.error(msg)
    with c2:
        st.markdown("### Log in")
        with st.container(border=True):
            with st.form("login_form"):
                lu = st.text_input("Username", key="log_u")
                lp = st.text_input("Password", type="password", key="log_p")
                go = st.form_submit_button("Log in", type="primary", use_container_width=True)
            if go:
                ok, user = auth.try_login(lu, lp)
                if not ok or user is None:
                    st.error("Invalid username or password.")
                else:
                    st.session_state.logged_in = True
                    st.session_state.user_id = user["user_id"]
                    st.session_state.username = user["username"]
                    st.session_state.role = user["role"]
                    st.session_state.nav_page = "home"
                    st.success("Welcome back!")
                    st.rerun()

elif st.session_state.nav_page == "home":
    hero(
        "Community Exchange",
        "Grassroots micro-events where admission is a **concrete contribution** to the host’s needs list.",
    )
    uname = st.session_state.username
    role = st.session_state.role
    with st.container(border=True):
        st.markdown(f"### Welcome back, **{uname}**")
        if role == "architect":
            st.markdown(
                "You’re signed in as an **Event Architect**. Use the sidebar to open your **Event Architect hub** "
                "to publish events and manage each event’s **needs list**, or visit the **Resource Assistant** "
                "for quick questions about what’s still open across your events."
            )
        elif role == "collaborator":
            st.markdown(
                "You’re signed in as a **Collaborator**. Use the sidebar to open **Collaborator hub** to browse "
                "events, **claim** something from a needs list, and view your **entry passes**—or chat with the "
                "**Resource Assistant** if you’re not sure what to bring."
            )
        else:
            st.markdown(
                "You’re signed in. Pick a view from the **sidebar** to continue."
            )
        st.caption("Tip: use **Home** in the sidebar anytime to return here.")

elif st.session_state.nav_page == "architect":
    page_guard("architect")
    render_architect_dashboard(store)

elif st.session_state.nav_page == "collaborator":
    page_guard("collaborator")
    render_collaborator_dashboard(store)

elif st.session_state.nav_page == "ai":
    page_guard(None)
    render_ai_page(store)

else:
    st.session_state.nav_page = "home"
    st.rerun()
