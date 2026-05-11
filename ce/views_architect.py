"""Streamlit UI: Event Architect dashboard."""

from __future__ import annotations

from datetime import date, time

import streamlit as st

from ce.event_service import EventService, need_remaining
from ce.layout import hero
from ce.store import AppStore


def render_architect_dashboard(store: AppStore) -> None:
    svc = EventService(store)

    hero(
        "Event Architect hub",
        "Create and manage micro-events and their **needs lists**. Changes persist to `events.json`.",
    )

    t1, t2 = st.tabs(["Events", "Needs lists"])

    with t1:
        st.markdown("### Create event")
        with st.container(border=True):
            with st.form("create_event", clear_on_submit=True):
                c1, c2 = st.columns(2)
                with c1:
                    title = st.text_input("Title", max_chars=80, help="2–80 characters after trimming.")
                with c2:
                    location = st.text_input("Location", max_chars=120, placeholder="e.g. Community room A")
                dcol, tcol = st.columns(2)
                with dcol:
                    ev_date = st.date_input("Event date", help="Required — use the calendar picker.")
                with tcol:
                    ev_time = st.time_input("Start time", value=time(18, 0), help="Required.")
                desc = st.text_area("Description", max_chars=2000, height=120)
                submitted = st.form_submit_button("Create event", type="primary", use_container_width=True)
            if submitted:
                from ce.validation import combine_event_datetime

                dt_str = combine_event_datetime(ev_date, ev_time)
                ok, msg = svc.create_event(title, dt_str, location, desc)
                if ok:
                    st.success(msg)
                else:
                    st.error(msg)

        st.divider()
        st.markdown("### Manage events")
        if not store.events:
            st.info("No events yet. Create one above.")
        else:
            labels = [f"{e['title']} ({e['event_id']})" for e in store.events]
            idx = st.selectbox("Select event", range(len(labels)), format_func=lambda i: labels[i])
            ev = store.events[idx]
            with st.container(border=True):
                with st.form("edit_event"):
                    e1, e2 = st.columns(2)
                    with e1:
                        etitle = st.text_input("Title", value=ev["title"], max_chars=80)
                    with e2:
                        eloc = st.text_input("Location", value=ev.get("location", ""), max_chars=120)
                    from ce.validation import parse_stored_datetime

                    pd, pt = parse_stored_datetime(ev.get("datetime", ""))
                    d_default = pd or date.today()
                    t_default = pt or time(18, 0)
                    c3, c4 = st.columns(2)
                    with c3:
                        ed = st.date_input("Event date", value=d_default, key="ed_date")
                    with c4:
                        et_t = st.time_input("Start time", value=t_default, key="ed_time")
                    edesc = st.text_area("Description", value=ev.get("description", ""), max_chars=2000, height=100)
                    u1, u2 = st.columns(2)
                    with u1:
                        upd = st.form_submit_button("Save changes", use_container_width=True)
                    with u2:
                        dele = st.form_submit_button("Delete event", use_container_width=True)
                    if upd:
                        from ce.validation import combine_event_datetime

                        dt_str = combine_event_datetime(ed, et_t)
                        ok, msg = svc.update_event(ev, etitle, dt_str, eloc, edesc)
                        if ok:
                            st.success(msg)
                        else:
                            st.error(msg)
                    if dele:
                        svc.delete_event_by_index(idx)
                        st.success("Event removed (related passes deleted).")
                        st.rerun()

    with t2:
        st.markdown("### Needs lists (per event)")
        if not store.events:
            st.warning("Create an event first.")
        else:
            names = [e["title"] for e in store.events]
            ei = st.selectbox("Pick event", range(len(names)), format_func=lambda i: names[i])
            ev = store.events[ei]
            st.markdown(f"**{ev['title']}** · {ev.get('datetime')} · _{ev.get('location')}_")

            with st.container(border=True):
                st.markdown("#### Add a need")
                with st.form("add_need", clear_on_submit=True):
                    a1, a2 = st.columns([3, 1])
                    with a1:
                        nd = st.text_input("What is needed?", placeholder="e.g. HDMI cables", max_chars=200)
                    with a2:
                        nq = st.number_input("Quantity", min_value=1, value=1, step=1)
                    add = st.form_submit_button("Add need", type="primary")
                if add:
                    ok, msg = svc.add_need(ev, nd, nq)
                    if ok:
                        st.success(msg)
                    else:
                        st.error(msg)

            if not ev.get("needs"):
                st.info("No needs for this event yet.")
            else:
                for need in ev["needs"]:
                    rem = need_remaining(need)
                    with st.expander(f"{need['description']} — **{rem}** / {need['quantity_needed']} still open"):
                        with st.form(f"need_{need['need_id']}"):
                            d2 = st.text_input("Description", value=need["description"], max_chars=200, key=f"d_{need['need_id']}")
                            q2 = st.number_input(
                                "Quantity needed",
                                min_value=1,
                                value=int(need["quantity_needed"]),
                                key=f"q_{need['need_id']}",
                            )
                            s1, s2 = st.columns(2)
                            with s1:
                                save_need = st.form_submit_button("Save need")
                            with s2:
                                del_need = st.form_submit_button("Delete need")
                            if save_need:
                                ok, msg = svc.update_need(need, d2, int(q2))
                                if ok:
                                    st.success(msg)
                                else:
                                    st.error(msg)
                            if del_need:
                                svc.delete_need(ev, need["need_id"])
                                st.success("Need removed; related passes cleared.")
                                st.rerun()
