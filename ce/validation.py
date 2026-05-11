"""Input validation — addresses Phase 1 feedback (no arbitrary junk persisted)."""

from __future__ import annotations

import re
from datetime import date, datetime, time
from typing import Optional, Tuple

from ce.config import (
    MAX_DESCRIPTION_LEN,
    MAX_LOCATION_LEN,
    MAX_NEED_DESC_LEN,
    MAX_TITLE_LEN,
    MIN_NEED_DESC_LEN,
    MIN_PASSWORD_LEN,
    MIN_TITLE_LEN,
    USERNAME_PATTERN,
)


def validate_username(username: str) -> Tuple[bool, str]:
    raw = (username or "").strip()
    if not raw:
        return False, "Username is required."
    if not re.match(USERNAME_PATTERN, raw):
        return (
            False,
            "Username must be 3–30 characters and use only letters, numbers, and underscores.",
        )
    return True, raw


def validate_password(password: str) -> Tuple[bool, str]:
    if not password:
        return False, "Password is required."
    if len(password) < MIN_PASSWORD_LEN:
        return False, f"Password must be at least {MIN_PASSWORD_LEN} characters."
    if not any(c.isalpha() for c in password) or not any(c.isdigit() for c in password):
        return False, "Password must include at least one letter and one number."
    return True, ""


def validate_event_title(title: str) -> Tuple[bool, str]:
    t = (title or "").strip()
    if len(t) < MIN_TITLE_LEN:
        return False, f"Title must be at least {MIN_TITLE_LEN} characters (after trimming spaces)."
    if len(t) > MAX_TITLE_LEN:
        return False, f"Title must be at most {MAX_TITLE_LEN} characters."
    return True, t


def validate_location(location: str) -> Tuple[bool, str]:
    loc = (location or "").strip()
    if len(loc) > MAX_LOCATION_LEN:
        return False, f"Location must be at most {MAX_LOCATION_LEN} characters."
    return True, loc if loc else "TBD"


def validate_description(description: str) -> Tuple[bool, str]:
    d = (description or "").strip()
    if len(d) > MAX_DESCRIPTION_LEN:
        return False, f"Description must be at most {MAX_DESCRIPTION_LEN} characters."
    return True, d


def validate_need_description(text: str) -> Tuple[bool, str]:
    s = (text or "").strip()
    if len(s) < MIN_NEED_DESC_LEN:
        return False, f"Need description must be at least {MIN_NEED_DESC_LEN} characters."
    if len(s) > MAX_NEED_DESC_LEN:
        return False, f"Need description must be at most {MAX_NEED_DESC_LEN} characters."
    return True, s


def combine_event_datetime(d: date, t: time) -> str:
    """Store as ISO-like string for display and chatbot context."""
    dt = datetime.combine(d, t)
    return dt.strftime("%Y-%m-%d %H:%M")


def parse_stored_datetime(value: str) -> Tuple[Optional[date], Optional[time]]:
    """Parse stored 'YYYY-MM-DD HH:MM' or legacy free text (best effort)."""
    if not value or value.strip().upper() == "TBD":
        return None, None
    s = value.strip()
    for fmt in ("%Y-%m-%d %H:%M", "%Y-%m-%d %H:%M:%S", "%Y-%m-%d"):
        try:
            dt = datetime.strptime(s, fmt)
            return dt.date(), dt.time()
        except ValueError:
            continue
    return None, None
