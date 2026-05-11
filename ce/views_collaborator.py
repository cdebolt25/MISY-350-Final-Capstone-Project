"""Streamlit UI: Collaborator dashboard."""

from __future__ import annotations

import streamlit as st

from ce.event_service import EventService, need_remaining
from ce.layout import hero
from ce.store import AppStore


def render_collaborator_dashboard(store: AppStore) -> None:
    svc = EventService(store)

    hero(
        "Collaborator hub",
        "Browse events, **claim** items from the needs list, and manage your **entry passes**.",
    )

    tab_a, tab_b = st.tabs(["Discover & claim", "My entry passes"])

    with tab_a:
        st.markdown("### Upcoming events")
        if not store.events:
            st.info("No events published yet.")
        else:
            for ev in store.events:
                with st.container(border=True):
                    st.subheader(ev["title"])
                    st.caption(f"{ev.get('datetime')} · {ev.get('location')}")
                    st.write(ev.get("description") or "")
                    open_needs = [n for n in ev.get("needs", []) if need_remaining(n) > 0]
                    if not ev.get("needs"):
                        st.write("_No needs listed yet._")
                    elif not open_needs:
                        st.success("All needs are covered for this event.")
                    else:
                        opts = [f"{n['description']} ({need_remaining(n)} open)" for n in open_needs]
                        choice = st.selectbox(
                            "Choose a need to sponsor",
                            range(len(opts)),
                            format_func=lambda i: opts[i],
                            key=f"pick_{ev['event_id']}",
                        )
                        qty = st.number_input(
                            "Units you are bringing",
                            min_value=1,
                            max_value=need_remaining(open_needs[choice]),
                            key=f"qty_{ev['event_id']}",
                        )
                        if st.button("Claim & get entry pass", key=f"btn_{ev['event_id']}", type="primary"):
                            need = open_needs[choice]
                            ok, res = svc.claim_need(
                                ev,
                                need,
                                st.session_state.user_id,
                                st.session_state.username,
                                int(qty),
                            )
                            if ok:
                                st.success(f"Pass **{res}** issued. See **My entry passes**.")
                                st.balloons()
                            else:
                                st.error(res)

    with tab_b:
        st.markdown("### My entry passes")
        mine = svc.passes_for_user(st.session_state.user_id)
        if not mine:
            st.info("You have no passes yet. Claim a need from an event.")
        else:
            for p in mine:
                with st.container(border=True):
                    st.markdown(f"**{p['pass_id']}** · {p['event_title']}")
                    st.write(f"Contribution: **{p['need_description']}** × {p['quantity']}")
                    st.caption(f"Issued {p.get('created_at', '')}")
                    if st.button("Cancel this contribution", key=f"cx_{p['pass_id']}"):
                        svc.cancel_pass(p)
                        st.success("Contribution cancelled; pass removed.")
                        st.rerun()
