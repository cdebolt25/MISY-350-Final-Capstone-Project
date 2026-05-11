"""JSON-backed application store (load/save)."""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, List

from ce.config import EVENTS_FILE, PASSES_FILE, USERS_FILE


def _load_json(path: Path, default: Any) -> Any:
    if path.exists():
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)
    return default


def _save_json(path: Path, data: Any) -> None:
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=4)


@dataclass
class AppStore:
    """Holds users, events, passes lists and persists to JSON."""

    users: List[dict] = field(default_factory=list)
    events: List[dict] = field(default_factory=list)
    passes: List[dict] = field(default_factory=list)

    @classmethod
    def load(cls) -> "AppStore":
        return cls(
            users=_load_json(USERS_FILE, []),
            events=_load_json(EVENTS_FILE, []),
            passes=_load_json(PASSES_FILE, []),
        )

    def save_users(self) -> None:
        _save_json(USERS_FILE, self.users)

    def save_events(self) -> None:
        _save_json(EVENTS_FILE, self.events)

    def save_passes(self) -> None:
        _save_json(PASSES_FILE, self.passes)
