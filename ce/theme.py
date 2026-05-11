"""Brand colors + global CSS (Streamlit theme is in .streamlit/config.toml)."""

from __future__ import annotations

import html

import streamlit as st


def inject_global_styles() -> None:
    """Subtle gradients and accents applied app-wide."""
    st.markdown(
        """
<style>
/* Soft corner glow behind main content */
[data-testid="stAppViewContainer"] {
    background-image:
        radial-gradient(ellipse 900px 500px at 90% -10%, rgba(13, 148, 136, 0.12), transparent 55%),
        radial-gradient(ellipse 700px 400px at 5% 110%, rgba(234, 88, 12, 0.10), transparent 50%);
}
[data-testid="stHeader"] { background-color: transparent; }

/* Sidebar: slightly richer band + accent on dividers */
[data-testid="stSidebar"] section .stMarkdown strong { color: #0f766e; }

/* Primary buttons inherit theme; boost label weight */
[data-testid="stBaseButton-primary"] span { font-weight: 650; letter-spacing: 0.02em; }

/* Tab strip */
.stTabs [data-baseweb="tab-list"] button { font-weight: 600; color: #115e59; }
.stTabs [aria-selected="true"] { color: #0d9488 !important; border-bottom-color: #0d9488 !important; }

/* Expander borders */
[data-testid="stExpander"] details { border: 1px solid rgba(13, 148, 136, 0.25); border-radius: 10px; }
</style>
        """,
        unsafe_allow_html=True,
    )


def hero_banner(title: str, subtitle_md: str, tagline: str = "") -> None:
    """Highlighted title strip; subtitle keeps Streamlit markdown (bold, links)."""
    safe_title = html.escape(title)
    tag = html.escape(tagline) if tagline else "Community Exchange"
    st.markdown(
        f"""
<div style="
    background: linear-gradient(115deg, rgba(224, 247, 246, 0.95) 0%, rgba(255, 253, 247, 0.98) 55%, rgba(254, 243, 199, 0.35) 100%);
    border: 1px solid rgba(13, 148, 136, 0.28);
    border-left: 6px solid #0d9488;
    border-radius: 14px;
    padding: 1.25rem 1.5rem;
    margin-bottom: 1.25rem;
    box-shadow: 0 4px 24px rgba(13, 148, 136, 0.08);
">
  <span style="
    display: inline-block;
    font-size: 0.78rem;
    font-weight: 700;
    letter-spacing: 0.06em;
    text-transform: uppercase;
    color: #0f766e;
    background: rgba(13, 148, 136, 0.12);
    padding: 0.2rem 0.55rem;
    border-radius: 6px;
    margin-bottom: 0.5rem;
">{tag}</span>
  <h1 style="
    margin: 0;
    padding: 0;
    font-size: clamp(1.75rem, 4vw, 2.35rem);
    font-weight: 800;
    color: #134e4a;
    line-height: 1.15;
">{safe_title}</h1>
</div>
""",
        unsafe_allow_html=True,
    )
    st.markdown(subtitle_md)
