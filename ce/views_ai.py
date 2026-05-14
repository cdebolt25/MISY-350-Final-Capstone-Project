"""Streamlit UI: OpenAI Resource Assistant + fallback."""

from __future__ import annotations

import streamlit as st

from ce.assistant import get_api_key_from_secrets, hardcoded_reply, openai_reply
from ce.layout import hero
from ce.store import AppStore


def render_ai_page(store: AppStore) -> None:
    hero(
        "Resource Assistant",
        "Ask how to contribute, what is still needed, or how claiming works. "
        "Uses **OpenAI** when `OPENAI_API_KEY` is configured; otherwise uses the built-in rules.",
    )

    api_key = get_api_key_from_secrets()
    with st.container(border=True):
        if not api_key:
            st.info(
                "No `OPENAI_API_KEY` detected. Locally: add **`.streamlit/secrets.toml`** "
                "(see `.streamlit/secrets.toml.example`) or set the env var. "
                "On **Streamlit Community Cloud**: paste the same TOML line in **App settings → Secrets** "
                "(gitignored files are not on GitHub). The assistant still works offline via rules."
            )
        else:
            st.success("OpenAI is enabled (key detected).")

        with st.expander("Troubleshooting OpenAI on Streamlit Cloud"):
            st.markdown(
                """
1. **Secrets UI:** [Streamlit Cloud secrets](https://docs.streamlit.io/streamlit-community-cloud/deploy-your-app/secrets-management) — paste **plain TOML only** (do not wrap the file in Markdown code fences), e.g.  
   `OPENAI_API_KEY = "sk-..."`  
   If you used a section like `[openai]`, use `OPENAI_API_KEY` **inside** that section; this app reads both flat and `[openai]` keys.
2. **Save** secrets, then **Reboot** the app from the Cloud menu if it does not pick up changes.
3. If you see **(OpenAI error: …)** after asking a question, the key is loading but the API call failed (billing, model name, or invalid key) — read the message in the warning box.
"""
            )

        q = st.text_area(
            "Your question",
            height=100,
            placeholder='Example: What can I bring to the "Python Study Group" event?',
        )
        ask = st.button("Ask the assistant", type="primary", use_container_width=True)

    if ask:
        if not (q or "").strip():
            st.warning("Enter a question first.")
        else:
            role = st.session_state.role or "guest"
            used_ai, text = openai_reply(q.strip(), events=store.events, role=role, api_key=api_key)
            text = text or ""
            shown_openai = bool(used_ai and text.strip())
            if shown_openai:
                st.markdown("#### Assistant (OpenAI)")
                st.markdown(text)
            elif "(OpenAI error:" in text or "(OpenAI warning:" in text:
                st.warning(text)
            elif text.strip():
                # Any other failure string from assistant layer
                st.warning(text)
            if not shown_openai:
                st.markdown("#### Assistant (offline rules)")
                st.caption("Showing built-in replies because OpenAI did not return a usable answer above.")
                st.markdown(hardcoded_reply(q, store.events))
