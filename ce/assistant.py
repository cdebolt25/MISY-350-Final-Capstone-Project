"""Resource Assistant: OpenAI (Phase 2) with hardcoded fallback (Phase 1 behavior)."""

from __future__ import annotations

import json
import os
from typing import Any, List, Optional

from ce.event_service import need_remaining


def _event_snapshot_from_data(low: str, events: List[dict]) -> Optional[str]:
    """
    Answer architect/sponsor-style questions from JSON when OpenAI is off or skipped.
    Fires only when an event title appears in the question and the intent reads like
    inventory of open needs / claims — avoids the old false match on substring 'claim' in 'claimed'.
    """
    if not events:
        return None
    wants_detail = (
        "needs list" in low
        or "still open" in low
        or "what is still" in low
        or "what's still" in low
        or ("who" in low and "claimed" in low)
        or ("remain" in low and "need" in low)
    )
    if not wants_detail:
        return None

    for ev in events:
        ttl = ev.get("title", "").strip().lower()
        if len(ttl) < 2 or ttl not in low:
            continue

        lines_open: List[str] = []
        lines_done: List[str] = []

        for need in ev.get("needs", []):
            rem = need_remaining(need)
            desc = need.get("description", "Item")
            if rem > 0:
                lines_open.append(
                    f"• **{desc}** — **{rem}** still needed (total target: {need.get('quantity_needed', '?')})"
                )
            for c in need.get("contributions", []):
                who = c.get("username") or "Someone"
                q = c.get("quantity", "?")
                lines_done.append(f"• **{desc}**: {who} × {q}")

        parts = [
            f"### {ev.get('title', 'Event')} — from saved event data\n",
            "**Still open:**",
            "\n".join(lines_open) if lines_open else "• _(Fully covered — nothing left open on this list.)_",
            "",
            "**Claimed so far:**",
            "\n".join(lines_done) if lines_done else "• _(No contributions logged yet.)_",
        ]
        return "\n".join(parts)

    return None


def hardcoded_reply(message: str, events: List[dict]) -> str:
    low = message.strip().lower()

    snap = _event_snapshot_from_data(low, events)
    if snap:
        return snap

    if "what can i bring" in low or "what should i bring" in low:
        for ev in events:
            if ev["title"].lower() in low:
                lines = []
                for need in ev.get("needs", []):
                    rem = need_remaining(need)
                    if rem > 0:
                        lines.append(
                            f"• {need['description']} — still need **{rem}** (of {need['quantity_needed']})"
                        )
                if not lines:
                    return f"Everything on the needs list for **{ev['title']}** is fully covered. Thanks, community!"
                return f"For **{ev['title']}**, you could still contribute:\n\n" + "\n".join(lines)
        return (
            "Name the event in your question (use the exact title from the catalog), for example: "
            "*What can I bring to the Python Study Group?*"
        )

    if "when" in low and "event" in low:
        if not events:
            return "No upcoming events are published yet. Check back soon!"
        lines = [
            f"• **{e['title']}** — {e.get('datetime', 'TBD')} @ {e.get('location', 'TBD')}" for e in events
        ]
        return "Here is what is on the calendar:\n\n" + "\n".join(lines)

    # Narrow match: substring "claim" matches "claimed" — do not use "how"+"claim" loosely.
    if any(
        p in low
        for p in (
            "how do i claim",
            "how to claim",
            "how can i claim",
            "how does claiming",
            "how claiming",
        )
    ):
        return (
            "Go to **Collaborator** in the sidebar, open **Discover & claim**, pick an event, "
            "choose an open need, and enter how many units you can bring. You will get a digital entry pass."
        )

    if low in ("hi", "hello", "hey") or low.startswith("hello ") or low.startswith("hi "):
        return (
            "Hi! I am the Resource Assistant. Ask what you can bring to a specific event, "
            "how claiming works, or when events are scheduled."
        )

    return (
        "Try asking:\n"
        "- *What can I bring to the Python Study Group?* (use a real event title)\n"
        "- *How do I claim a need?*\n"
        "- *When are the events?*\n"
        "- Say *hello*"
    )


def build_events_context(events: List[dict], include_claims: bool) -> str:
    """Compact JSON-like summary for the LLM."""
    out: List[dict] = []
    for ev in events:
        row: dict[str, Any] = {
            "event_id": ev.get("event_id"),
            "title": ev.get("title"),
            "datetime": ev.get("datetime"),
            "location": ev.get("location"),
            "description": (ev.get("description") or "")[:400],
            "needs": [],
        }
        for need in ev.get("needs", []):
            n = {
                "need_id": need.get("need_id"),
                "description": need.get("description"),
                "quantity_needed": need.get("quantity_needed"),
                "remaining": need_remaining(need),
            }
            if include_claims:
                n["contributions"] = need.get("contributions", [])
            row["needs"].append(n)
        out.append(row)
    return json.dumps(out, indent=2)


def openai_reply(
    user_message: str,
    *,
    events: List[dict],
    role: str,
    api_key: Optional[str],
    model: str = "gpt-4o-mini",
) -> tuple[bool, str]:
    """
    Returns (used_openai, text).
    If api_key is missing or the call fails, caller should use hardcoded fallback.
    """
    if not api_key or not api_key.strip():
        return False, ""

    try:
        from openai import OpenAI
    except ImportError:
        return (
            False,
            "(OpenAI error: The `openai` package is not installed. Run `pip install openai`, "
            "then restart Streamlit with the **same Python** you used for pip.)",
        )

    system = (
        "You are the Resource Coordinator for Community Exchange, a grassroots micro-events platform. "
        "Events have 'needs' lists (materials or logistics). Collaborators claim items to earn a digital entry pass. "
        "Answer only using the JSON context provided when it is relevant. Be concise, friendly, and practical. "
        "If the user asks what to bring, list remaining needs for matching events from the context. "
        f"The current user's role is: {role}."
    )
    ctx = build_events_context(events, include_claims=(role == "architect"))
    user_block = f"EVENTS_JSON:\n{ctx}\n\nUSER_QUESTION:\n{user_message}"

    try:
        client = OpenAI(api_key=api_key.strip())
        resp = client.chat.completions.create(
            model=os.environ.get("OPENAI_MODEL", model),
            messages=[
                {"role": "system", "content": system},
                {"role": "user", "content": user_block},
            ],
            max_tokens=600,
            temperature=0.4,
        )
        msg = resp.choices[0].message
        text = (msg.content or "").strip()
        if not text:
            return (
                False,
                "(OpenAI error: The model returned an empty reply — check billing, model "
                "`OPENAI_MODEL` value, or try again.)",
            )
        return True, text
    except Exception as exc:  # noqa: BLE001 — surface to UI
        return False, f"(OpenAI error: {exc})"


def get_api_key_from_secrets() -> Optional[str]:
    """
    Resolve OpenAI key for local `.streamlit/secrets.toml`, Streamlit Cloud Secrets,
    or `OPENAI_API_KEY` in the process environment (Cloud may mirror top-level TOML).
    Supports optional TOML sections, e.g. `[openai]` with `OPENAI_API_KEY = "..."`.
    """

    def _normalize(val: object) -> Optional[str]:
        if val is None:
            return None
        s = str(val).strip()
        if not s or s.lower() == "example":
            return None
        return s

    env = _normalize(os.environ.get("OPENAI_API_KEY"))
    if env:
        return env

    try:
        import streamlit as st
    except ImportError:
        return None

    if not hasattr(st, "secrets"):
        return None

    se = st.secrets
    # Try top-level, then common nested layouts from tutorials / templates.
    paths: tuple[tuple[str, ...], ...] = (
        ("OPENAI_API_KEY",),
        ("openai", "OPENAI_API_KEY"),
        ("OPENAI", "API_KEY"),
    )
    for path in paths:
        try:
            cur: Any = se
            for key in path:
                cur = cur[key]
            got = _normalize(cur)
            if got:
                return got
        except Exception:
            continue

    try:
        if hasattr(se, "OPENAI_API_KEY"):
            got = _normalize(getattr(se, "OPENAI_API_KEY"))
            if got:
                return got
    except Exception:
        pass

    return None
