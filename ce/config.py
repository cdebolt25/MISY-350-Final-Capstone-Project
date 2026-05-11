"""Paths and constants for Community Exchange (Phase 2)."""

from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
USERS_FILE = BASE_DIR / "users.json"
EVENTS_FILE = BASE_DIR / "events.json"
PASSES_FILE = BASE_DIR / "passes.json"

USERNAME_PATTERN = r"^[a-zA-Z0-9_]{3,30}$"
MIN_PASSWORD_LEN = 8
MAX_TITLE_LEN = 80
MIN_TITLE_LEN = 2
MAX_LOCATION_LEN = 120
MAX_DESCRIPTION_LEN = 2000
MIN_NEED_DESC_LEN = 2
MAX_NEED_DESC_LEN = 200
