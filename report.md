Report: Phase 1 to Phase 2 (Community Exchange): Chance DeBolt (solo)

Phase 1 focused on shippable behavior without external APIs: authentication, events, needs lists, claims, passes, and JSON persistence. Phase 2 added OpenAI for more flexible answers while keeping the Phase 1 rule-based assistant as a fallback when no API key exists or the API call fails, so the application always produces a response.

Phase 1 contributions included a single entry app with session-state navigation, role-gated architect and collaborator hubs, an application store for loading and saving data, and a hardcoded reply path for recurring user intents such as what to bring or when events occur. Phase 2 contributions included an OpenAI reply function with compact event JSON as context, configuration of OPENAI_API_KEY through environment variables or Streamlit secrets for local and cloud use, an optional OPENAI_MODEL override, and documentation and user interface guidance explaining that Streamlit Community Cloud uses its own interface.

Phase 1 issues included assistant behavior that was sensitive to exact phrasing, and string-matching edge cases such as distinguishing claim from claimed. As the interface grew, concentrating logic in one place risked a difficult-to-maintain file, so domain work moved into service classes and views stayed relatively shallow.

One refactoring area was API key resolution. The original approach assumed a single flat secret and checked membership before reading OPENAI_API_KEY from Streamlit secrets. That pattern fails when secrets use nested TOML sections or when Community Cloud exposes keys differently. The refactored approach checks the environment variable first, then tries several nested paths with safe lookups and normalizes placeholder values so deployment setups vary less.

Object-oriented structure appears in a dataclass that owns users, events, and passes plus persistence, and in EventService and AuthService classes that receive the store in their constructors and expose methods such as create event or login. Memory keeps Streamlit views declarative and routes business rules through dedicated modules.

Design split configuration, validation, storage, services, and views. The AI system prompt grounds answers in injected JSON to limit hallucination, and the app degrades gracefully to offline rules when the model is unavailable. Testing followed a practical checklist in the project readme: accounts per role, CRUD flows, validation failures, and the assistant with a configured key.

Overall understanding includes that secrets must not be committed to GitHub, that runtime configuration through a local secrets file and cloud-hosted secrets aligns with how Streamlit exposes secrets at runtime, and that optional cloud AI reflects reliability and security tradeoffs rather than treating an API call as the only solution.
