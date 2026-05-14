# Community Exchange — Phase 2 (Final Project)

Grassroots micro-events: **Event Architects** publish events and needs lists; **Collaborators** claim contributions and receive digital entry passes. Data persists to JSON. A **Resource Assistant** uses the OpenAI API when configured, with an offline rules fallback.

## Run locally

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
streamlit run app.py
```

Open the URL Streamlit prints (usually `http://localhost:8501`).

## OpenAI (optional but required for full AI credit)

1. Copy `.streamlit/secrets.toml.example` to `.streamlit/secrets.toml`.
2. Set `OPENAI_API_KEY` to a valid key, **or** set the `OPENAI_API_KEY` environment variable before launching.

If no key is present, the Resource Assistant still answers using the built-in rule set (offline).

Optional: override the model with environment variable `OPENAI_MODEL` (default `gpt-4o-mini`).

## Streamlit Community Cloud (GitHub deploy)

GitHub does not include `.streamlit/secrets.toml` (gitignored). For the **hosted** app, open [Secrets management](https://docs.streamlit.io/streamlit-community-cloud/deploy-your-app/secrets-management), then **App settings → Secrets**, and paste **plain TOML only** (no Markdown code fences), for example:

```toml
OPENAI_API_KEY = "sk-..."
```

Save, then **Reboot** the app if the key is not detected. If you used a TOML section like `[openai]`, put `OPENAI_API_KEY` inside that section; the app checks both layouts.

## Multi-view navigation (session state)

One entrypoint, **`app.py`**. The sidebar sets `st.session_state.nav_page` (`home`, `architect`, `collaborator`, `ai`) and reruns — same pattern as multipage flows for class demos, without Streamlit’s `pages/` folder (avoids `st.switch_page` path bugs on some Windows setups).

- **Home:** register / log in, or post-login checklist.
- **Architect hub:** `ce/views_architect.py` — event + needs CRUD (architect role only).
- **Collaborator hub:** `ce/views_collaborator.py` — claim + passes (collaborator only).
- **Resource Assistant:** `ce/views_ai.py` — OpenAI + offline fallback (any signed-in role).

## Demo / rubric checklist

Prepare **at least one test account per role** (register in the UI or reuse existing `users.json`):

1. **Architect:** create event using **date** and **time** pickers → add needs → edit/delete as needed.
2. **Collaborator:** claim a need → verify pass → cancel pass (stock returns).
3. **Validation:** try invalid username (e.g. `ab`), weak password (no digit), or empty title — saves should be **blocked** with clear errors.
4. **AI:** with a key set, ask an app-specific question (e.g. what is still needed for an event by title).

## Project structure (OOP / separation)

| Area | Location |
|------|-----------|
| Paths & limits | `ce/config.py` |
| Input validation | `ce/validation.py` |
| JSON load/save | `ce/store.py` (`AppStore`) |
| Auth | `ce/auth_service.py` (`AuthService`) |
| Events / needs / passes logic | `ce/event_service.py` (`EventService`) |
| Assistant (OpenAI + fallback context) | `ce/assistant.py` |
| Streamlit layout guards | `ce/layout.py` |
| UI per area | `ce/views_*.py` |
| Entry + auth | `app.py` |

## Individual report & AI planning records

See `docs/FINAL_REPORT_OUTLINE.md` and `planning/TEMPLATE_PLANNING_RECORD.md` for section prompts your course rubric expects (fill in names, dates, and **Origin Prompt** text for grading).
