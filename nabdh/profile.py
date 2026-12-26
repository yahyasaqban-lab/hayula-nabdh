#!/usr/bin/env python3
"""Personalization profile, Voice/Avatar settings, and Mobile Widget Grid config."""
import json
from datetime import datetime, timezone
from pathlib import Path

from nabdh.paths import get_subpath


def _profile_file() -> Path:
    return get_subpath("profile.json")


DEFAULT_WIDGETS = [
    {"id": "pulse_hero", "title": "Nabdh Pulse & Voice", "title_ar": "نبض والصوت", "enabled": True, "size": "wide"},
    {"id": "brief", "title": "Morning Pulse Brief", "title_ar": "الملخص الصباحي", "enabled": True, "size": "wide"},
    {"id": "approvals", "title": "One-Tap Approvals", "title_ar": "الموافقات الفورية", "enabled": True, "size": "half"},
    {"id": "goals", "title": "Active Goals Ring", "title_ar": "حلقة الأهداف", "enabled": True, "size": "half"},
    {"id": "spaces", "title": "Pinned Spaces Shelf", "title_ar": "مساحاتي المثبتة", "enabled": True, "size": "wide"},
    {"id": "network", "title": "Hayula Agent Network", "title_ar": "شبكة وكلاء هيولى", "enabled": True, "size": "half"},
    {"id": "tickets", "title": "Hayula Tickets", "title_ar": "تذاكر هيولى", "enabled": True, "size": "half"},
    {"id": "activity", "title": "Live Activity Feed", "title_ar": "سجل النشاط المباشر", "enabled": True, "size": "wide"},
]

DEFAULT_PROFILE = {
    "agent_name": "Nabdh",
    "agent_name_ar": "نبض",
    "persona": "proactive",
    "tone": "Concise, warm, action-oriented local companion. Asks before irreversible steps.",
    "voice_preset": "warm",
    "voice_rate": 1.0,
    "avatar_theme": "dragon_pulse",
    "language": "ar",
    "default_model": "qwen4:35b-a3b",
    "quiet_hours": [23, 7],
    "widgets": DEFAULT_WIDGETS,
}


def load_profile() -> dict:
    pf = _profile_file()
    if pf.exists():
        try:
            saved = json.loads(pf.read_text(encoding="utf-8"))
            merged = {**DEFAULT_PROFILE, **saved}
            if not merged.get("widgets"):
                merged["widgets"] = DEFAULT_WIDGETS
            return merged
        except Exception:
            pass
    return json.loads(json.dumps(DEFAULT_PROFILE))


def save_profile(updates: dict) -> dict:
    current = load_profile()
    allowed_keys = set(DEFAULT_PROFILE.keys())
    for k, v in updates.items():
        if k in allowed_keys:
            current[k] = v
    current["updated_at"] = datetime.now(timezone.utc).isoformat()
    _profile_file().write_text(json.dumps(current, indent=2, ensure_ascii=False), encoding="utf-8")
    return current


def update_widgets(widgets: list) -> dict:
    """Save reordered/toggled mobile home widgets."""
    clean = []
    seen = set()
    for w in widgets:
        wid = str(w.get("id", "")).strip()
        if not wid or wid in seen:
            continue
        seen.add(wid)
        clean.append({
            "id": wid,
            "title": str(w.get("title", wid)),
            "title_ar": str(w.get("title_ar", w.get("title", wid))),
            "enabled": bool(w.get("enabled", True)),
            "size": "half" if w.get("size") == "half" else "wide",
        })
    return save_profile({"widgets": clean or DEFAULT_WIDGETS})
