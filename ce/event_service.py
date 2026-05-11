"""Event and needs-list business logic."""

from __future__ import annotations

from datetime import datetime, timezone
from typing import List, Optional, Tuple

from ce.auth_service import new_id
from ce.store import AppStore
from ce.validation import validate_description, validate_event_title, validate_location, validate_need_description


def need_remaining(need: dict) -> int:
    claimed = sum(c.get("quantity", 0) for c in need.get("contributions", []))
    return max(0, int(need.get("quantity_needed", 0)) - claimed)


class EventService:
    def __init__(self, store: AppStore):
        self._store = store

    def event_by_id(self, eid: str) -> Optional[dict]:
        for e in self._store.events:
            if e.get("event_id") == eid:
                return e
        return None

    def create_event(self, title: str, datetime_str: str, location: str, description: str) -> Tuple[bool, str]:
        ok_t, msg_t = validate_event_title(title)
        if not ok_t:
            return False, msg_t
        if not (datetime_str or "").strip():
            return False, "Date and time are required (use the pickers on the form)."
        ok_l, loc = validate_location(location)
        if not ok_l:
            return False, loc
        ok_d, desc = validate_description(description)
        if not ok_d:
            return False, desc
        self._store.events.append(
            {
                "event_id": new_id("EVT"),
                "title": msg_t,
                "datetime": datetime_str.strip(),
                "location": loc,
                "description": desc,
                "needs": [],
            }
        )
        self._store.save_events()
        return True, "Event created."

    def update_event(self, event: dict, title: str, datetime_str: str, location: str, description: str) -> Tuple[bool, str]:
        ok_t, msg_t = validate_event_title(title)
        if not ok_t:
            return False, msg_t
        if not (datetime_str or "").strip():
            return False, "Date and time are required."
        ok_l, loc = validate_location(location)
        if not ok_l:
            return False, loc
        ok_d, desc = validate_description(description)
        if not ok_d:
            return False, desc
        event["title"] = msg_t
        event["datetime"] = datetime_str.strip()
        event["location"] = loc
        event["description"] = desc
        self._store.save_events()
        return True, "Event updated."

    def delete_event_by_index(self, idx: int) -> None:
        ev = self._store.events.pop(idx)
        eid = ev["event_id"]
        self._store.passes[:] = [p for p in self._store.passes if p.get("event_id") != eid]
        self._store.save_events()
        self._store.save_passes()

    def add_need(self, event: dict, description: str, quantity: int) -> Tuple[bool, str]:
        ok, msg = validate_need_description(description)
        if not ok:
            return False, msg
        if quantity < 1:
            return False, "Quantity must be at least 1."
        event.setdefault("needs", []).append(
            {
                "need_id": new_id("NED"),
                "description": msg,
                "quantity_needed": int(quantity),
                "contributions": [],
            }
        )
        self._store.save_events()
        return True, "Need added."

    def update_need(self, need: dict, description: str, quantity_needed: int) -> Tuple[bool, str]:
        ok, msg = validate_need_description(description)
        if not ok:
            return False, msg
        if quantity_needed < 1:
            return False, "Quantity must be at least 1."
        claimed = sum(c.get("quantity", 0) for c in need.get("contributions", []))
        if quantity_needed < claimed:
            return (
                False,
                f"Quantity needed cannot be less than already claimed ({claimed}).",
            )
        need["description"] = msg
        need["quantity_needed"] = int(quantity_needed)
        self._store.save_events()
        return True, "Need updated."

    def delete_need(self, event: dict, need_id: str) -> None:
        event["needs"] = [n for n in event.get("needs", []) if n.get("need_id") != need_id]
        eid = event["event_id"]
        self._store.passes[:] = [
            p for p in self._store.passes if not (p.get("event_id") == eid and p.get("need_id") == need_id)
        ]
        self._store.save_events()
        self._store.save_passes()

    def claim_need(
        self, event: dict, need: dict, user_id: str, username: str, quantity: int
    ) -> Tuple[bool, str]:
        rem = need_remaining(need)
        if quantity < 1 or quantity > rem:
            return False, "Invalid quantity for the remaining need."
        claim_id = new_id("CLM")
        need.setdefault("contributions", []).append(
            {
                "claim_id": claim_id,
                "user_id": user_id,
                "username": username,
                "quantity": int(quantity),
            }
        )
        pid = new_id("PASS")
        self._store.passes.append(
            {
                "pass_id": pid,
                "claim_id": claim_id,
                "user_id": user_id,
                "username": username,
                "event_id": event["event_id"],
                "event_title": event["title"],
                "need_id": need["need_id"],
                "need_description": need["description"],
                "quantity": int(quantity),
                "created_at": datetime.now(timezone.utc).isoformat(),
            }
        )
        self._store.save_events()
        self._store.save_passes()
        return True, pid

    def cancel_pass(self, pass_record: dict) -> None:
        ev = self.event_by_id(pass_record["event_id"])
        cid = pass_record.get("claim_id")
        if ev:
            for need in ev.get("needs", []):
                if need.get("need_id") == pass_record.get("need_id"):
                    if cid:
                        need["contributions"] = [
                            c for c in need.get("contributions", []) if c.get("claim_id") != cid
                        ]
                    else:
                        need["contributions"] = [
                            c
                            for c in need.get("contributions", [])
                            if not (
                                c.get("user_id") == pass_record.get("user_id")
                                and c.get("quantity") == pass_record.get("quantity")
                                and c.get("username") == pass_record.get("username")
                            )
                        ]
                    break
        self._store.passes[:] = [p for p in self._store.passes if p.get("pass_id") != pass_record.get("pass_id")]
        self._store.save_events()
        self._store.save_passes()

    def passes_for_user(self, user_id: str) -> List[dict]:
        return [p for p in self._store.passes if p.get("user_id") == user_id]
