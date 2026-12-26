#!/usr/bin/env python3
"""Hayula Nabdh (هيولى نبض) — core state, approval gate, and activity timeline.

Local-first personal AI agent:
- Morning brief & mid-day proactive alerts via local models (Ollama / Local AI Studio)
- Pluggable watchers & connectors with per-connector permissions
- Approval gate + standing rules + structured activity timeline
- Zero cloud required.
"""
import json
import time
from datetime import datetime, timezone
from pathlib import Path

from nabdh.paths import get_home, get_subpath


def _state_file() -> Path:
    return get_subpath("state.json")


def _pending_file() -> Path:
    return get_subpath("pending_actions.jsonl")


def _log_file() -> Path:
    return get_subpath("nabdh.log")


def _activity_file() -> Path:
    return get_subpath("activity.jsonl")


def log(msg: str):
    line = f"[{datetime.now(timezone.utc).isoformat()}] {msg}"
    with open(_log_file(), "a", encoding="utf-8") as f:
        f.write(line + "\n")


def record_activity(
    kind: str,
    title: str,
    detail: str = "",
    actor: str = "nabdh",
    status: str = "info",
    meta: dict | None = None,
) -> dict:
    """Append a structured event to the Muse-style live Activity Timeline."""
    entry = {
        "id": f"ev-{int(time.time() * 1000)}",
        "ts": datetime.now(timezone.utc).isoformat(),
        "kind": kind,
        "title": title,
        "detail": detail,
        "actor": actor,
        "status": status,
        "meta": meta or {},
    }
    with open(_activity_file(), "a", encoding="utf-8") as f:
        f.write(json.dumps(entry, ensure_ascii=False) + "\n")
    return entry


def list_activity(limit: int = 40) -> list:
    """Return the most recent activity timeline events (newest first)."""
    af = _activity_file()
    if not af.exists():
        return []
    out = []
    for line in af.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        try:
            out.append(json.loads(line))
        except Exception:
            pass
    return list(reversed(out[-limit:]))


def load_state() -> dict:
    sf = _state_file()
    if sf.exists():
        try:
            return json.loads(sf.read_text(encoding="utf-8"))
        except Exception:
            pass
    return {
        "last_brief": None,
        "last_brief_text": "",
        "watcher_cursor": {},
        "standing_rules": [],
        "quiet_hours": [23, 7],
    }


def save_state(state: dict):
    _state_file().write_text(json.dumps(state, indent=2, ensure_ascii=False), encoding="utf-8")


def queue_action(action: dict) -> str:
    """Queue an action that needs approval (email send, payment, deploy, etc.)."""
    action = dict(action)
    action["id"] = f"act-{int(time.time() * 1000)}"
    action["queued_at"] = datetime.now(timezone.utc).isoformat()
    action["status"] = "pending"
    with open(_pending_file(), "a", encoding="utf-8") as f:
        f.write(json.dumps(action, ensure_ascii=False) + "\n")
    log(f"queued action {action['id']}: {action.get('kind', '?')}")
    record_activity(
        "approval_queued",
        f"Approval requested: {action.get('kind', 'action')}",
        action.get("description", ""),
        status="warn",
        meta={"action_id": action["id"]},
    )
    return action["id"]


def check_standing_rules(action: dict) -> bool:
    """Return True if a standing rule auto-approves this action kind."""
    state = load_state()
    for rule in state.get("standing_rules", []):
        if rule.get("kind") == action.get("kind") and rule.get("allow", False):
            return True
    return False


def pending_actions() -> list:
    pf = _pending_file()
    if not pf.exists():
        return []
    actions = []
    for line in pf.read_text(encoding="utf-8").splitlines():
        if line.strip():
            a = json.loads(line)
            if a.get("status") == "pending":
                actions.append(a)
    return actions


def resolve_action(action_id: str, approved: bool) -> bool:
    """Mark a pending action approved/rejected."""
    pf = _pending_file()
    if not pf.exists():
        return False
    lines = pf.read_text(encoding="utf-8").splitlines()
    found = False
    resolved_action = None
    out = []
    for line in lines:
        if not line.strip():
            continue
        a = json.loads(line)
        if a.get("id") == action_id:
            a["status"] = "approved" if approved else "rejected"
            a["resolved_at"] = datetime.now(timezone.utc).isoformat()
            found = True
            resolved_action = a
        out.append(json.dumps(a, ensure_ascii=False))
    pf.write_text("\n".join(out) + ("\n" if out else ""), encoding="utf-8")
    decision = "approved" if approved else "rejected"
    log(f"action {action_id} -> {decision}")
    if found and resolved_action:
        record_activity(
            f"approval_{decision}",
            f"Action {decision}: {resolved_action.get('kind', action_id)}",
            resolved_action.get("description", ""),
            actor="user",
            status="ok" if approved else "muted",
            meta={"action_id": action_id},
        )
    return found


# Backwards-compatible alias for scripts importing NABDH_HOME
NABDH_HOME = get_home()