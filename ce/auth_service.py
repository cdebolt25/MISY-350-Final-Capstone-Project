"""Authentication: registration and login (hashed passwords)."""

from __future__ import annotations

import hashlib
import uuid
from typing import Optional, Tuple

from ce.store import AppStore
from ce.validation import validate_password, validate_username


def hash_password(raw: str) -> str:
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()


def new_id(prefix: str) -> str:
    return f"{prefix}-{uuid.uuid4().hex[:8].upper()}"


class AuthService:
    def __init__(self, store: AppStore):
        self._store = store

    def find_user_by_username(self, name: str) -> Optional[dict]:
        n = (name or "").strip().lower()
        for u in self._store.users:
            if u["username"].lower() == n:
                return u
        return None

    def register(
        self, username: str, password: str, password_confirm: str, role: str
    ) -> Tuple[bool, str]:
        ok_u, msg_u = validate_username(username)
        if not ok_u:
            return False, msg_u
        ok_p, err_p = validate_password(password)
        if not ok_p:
            return False, err_p
        if password != password_confirm:
            return False, "Passwords do not match."
        if self.find_user_by_username(msg_u):
            return False, "That username is already taken."
        if role not in ("collaborator", "architect"):
            return False, "Invalid role."
        uid = new_id("USR")
        self._store.users.append(
            {
                "user_id": uid,
                "username": msg_u,
                "password_hash": hash_password(password),
                "role": role,
            }
        )
        self._store.save_users()
        return True, "Account created."

    def try_login(self, username: str, password: str) -> Tuple[bool, Optional[dict]]:
        """Login does not re-apply password composition rules (legacy accounts may predate them)."""
        if not (password or "").strip():
            return False, None
        u = self.find_user_by_username(username)
        if u is None:
            return False, None
        if u["password_hash"] != hash_password(password):
            return False, None
        return True, u
