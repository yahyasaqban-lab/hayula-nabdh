#!/usr/bin/env python3
"""Muse-style Spaces engine for Hayula Nabdh (هيولى نبض).

Describe a tracker, budget, planner, mood board, or shopping watchlist in chat
(or via the Spaces tab) and Nabdh builds an interactive, persistent Space you
can pin to your mobile Home Widget Grid or bottom dock.
"""
import json
import re
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Optional

from nabdh.core import record_activity
from nabdh.paths import get_dir


def _spaces_dir() -> Path:
    return get_dir("spaces")


DEFAULT_SPACES = [
    {
        "slug": "daily-pulse",
        "title": "Daily Routine",
        "title_ar": "الروتين اليومي",
        "kind": "tracker",
        "icon": "flame",
        "accent": "#64FFDA",
        "pinned": True,
        "description": "Morning brief, deep work blocks, and evening check-in.",
        "description_ar": "الملخص الصباحي، جلسات التركيز، ومراجعة المساء.",
        "items": [
            {"id": "i1", "text": "Review morning pulse brief", "done": True, "meta": "08:00"},
            {"id": "i2", "text": "Deep focus sprint (90m)", "done": False, "meta": "10:00"},
            {"id": "i3", "text": "Clear pending agent approvals", "done": False, "meta": "13:00"},
            {"id": "i4", "text": "Evening walk & hydration check", "done": False, "meta": "18:30"},
        ],
    },
    {
        "slug": "budget-deals",
        "title": "Budget & Deals",
        "title_ar": "الميزانية والعروض",
        "kind": "budget",
        "icon": "wallet",
        "accent": "#00B4D8",
        "pinned": True,
        "description": "Monthly spending cap and local price-drop watchlist.",
        "description_ar": "سقف المصروفات الشهرية ومتابعة انخفاض الأسعار.",
        "budget_limit": 1200,
        "currency": "USD",
        "items": [
            {"id": "b1", "text": "Cloud & Domains (hayula.xyz)", "amount": 48, "done": True, "meta": "Recurring"},
            {"id": "b2", "text": "Hardware NVMe Upgrade Watch", "amount": 185, "done": False, "meta": "Target < $170"},
            {"id": "b3", "text": "Coffee & Workspace", "amount": 95, "done": True, "meta": "This week"},
        ],
    },
    {
        "slug": "hayula-launch",
        "title": "Launch Planner",
        "title_ar": "خطة الإطلاق",
        "kind": "planner",
        "icon": "rocket",
        "accent": "#7b61ff",
        "pinned": True,
        "description": "Milestones across Hayula Nabdh, Agents, and Mobile.",
        "description_ar": "مراحل إطلاق هيولى نبض وتكامل الوكلاء والتطبيق.",
        "items": [
            {"id": "p1", "text": "Rebrand core engine to Hayula Nabdh", "done": True, "meta": "Milestone 1"},
            {"id": "p2", "text": "Pin Spaces & Approval widgets on phone", "done": False, "meta": "Milestone 2"},
            {"id": "p3", "text": "Connect Hayula Ticket & Uta A2A nodes", "done": False, "meta": "Milestone 3"},
        ],
    },
]


def _slugify(text: str) -> str:
    base = re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")
    if not base:
        base = f"space-{int(time.time())}"
    return base[:40]


def ensure_defaults():
    """Seed starter Spaces if the user has none yet."""
    sdir = _spaces_dir()
    if any(sdir.glob("*.json")):
        return
    now = datetime.now(timezone.utc).isoformat()
    for sp in DEFAULT_SPACES:
        data = {**sp, "created_at": now, "updated_at": now}
        (sdir / f"{sp['slug']}.json").write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")


def _compute_stats(space: dict) -> dict:
    items = space.get("items", [])
    total = len(items)
    done = sum(1 for it in items if it.get("done"))
    spent = sum(float(it.get("amount", 0) or 0) for it in items)
    return {
        "total": total,
        "done": done,
        "progress": int((done / total) * 100) if total else 0,
        "spent": round(spent, 2),
    }


def list_spaces(pinned_only: bool = False) -> list:
    ensure_defaults()
    out = []
    for f in sorted(_spaces_dir().glob("*.json")):
        try:
            sp = json.loads(f.read_text(encoding="utf-8"))
            sp["stats"] = _compute_stats(sp)
            if pinned_only and not sp.get("pinned"):
                continue
            out.append(sp)
        except Exception:
            pass
    out.sort(key=lambda s: (not s.get("pinned", False), s.get("created_at", "")))
    return out


def get_space(slug: str) -> Optional[dict]:
    ensure_defaults()
    f = _spaces_dir() / f"{slug}.json"
    if not f.exists():
        return None
    sp = json.loads(f.read_text(encoding="utf-8"))
    sp["stats"] = _compute_stats(sp)
    return sp


def save_space(space: dict) -> dict:
    slug = space.get("slug") or _slugify(space.get("title", "space"))
    space["slug"] = slug
    now = datetime.now(timezone.utc).isoformat()
    space.setdefault("created_at", now)
    space["updated_at"] = now
    space.setdefault("items", [])
    space.setdefault("pinned", True)
    space.setdefault("accent", "#64FFDA")
    space.setdefault("icon", "sparkles")
    (_spaces_dir() / f"{slug}.json").write_text(json.dumps(space, indent=2, ensure_ascii=False), encoding="utf-8")
    space["stats"] = _compute_stats(space)
    return space


def delete_space(slug: str) -> bool:
    f = _spaces_dir() / f"{slug}.json"
    if f.exists():
        f.unlink()
        record_activity("space_deleted", f"Removed Space: {slug}", "", actor="user", status="muted")
        return True
    return False


def add_item(slug: str, text: str, meta: str = "", amount: float | None = None) -> Optional[dict]:
    sp = get_space(slug)
    if not sp:
        return None
    item = {
        "id": f"it-{int(time.time() * 1000)}",
        "text": text.strip(),
        "done": False,
        "meta": meta.strip(),
    }
    if amount is not None:
        item["amount"] = float(amount)
    sp.setdefault("items", []).append(item)
    return save_space(sp)


def toggle_item(slug: str, item_id: str) -> Optional[dict]:
    sp = get_space(slug)
    if not sp:
        return None
    for it in sp.get("items", []):
        if it.get("id") == item_id:
            it["done"] = not it.get("done", False)
            break
    return save_space(sp)


def remove_item(slug: str, item_id: str) -> Optional[dict]:
    sp = get_space(slug)
    if not sp:
        return None
    sp["items"] = [it for it in sp.get("items", []) if it.get("id") != item_id]
    return save_space(sp)


def toggle_pin(slug: str, pinned: bool | None = None) -> Optional[dict]:
    sp = get_space(slug)
    if not sp:
        return None
    sp["pinned"] = (not sp.get("pinned", False)) if pinned is None else bool(pinned)
    return save_space(sp)


def generate_space_from_prompt(prompt: str) -> dict:
    """Muse-style Space builder: turn a natural-language description into a live Space."""
    p = (prompt or "").strip()
    low = p.lower()

    if any(k in low for k in ("budget", "expense", "money", "spend", "ميزانية", "مصروف", "مال")):
        kind, icon, accent = "budget", "wallet", "#00B4D8"
        title = p[:42] if len(p) <= 42 else "Smart Budget Space"
        items = [
            {"id": "g1", "text": "Fixed monthly essentials", "amount": 350, "done": False, "meta": "Fixed"},
            {"id": "g2", "text": "Subscriptions & AI tools", "amount": 45, "done": False, "meta": "Monthly"},
            {"id": "g3", "text": "Savings target", "amount": 250, "done": False, "meta": "Goal"},
        ]
    elif any(k in low for k in ("trip", "travel", "flight", "hotel", "سفر", "رحلة", "فندق")):
        kind, icon, accent = "planner", "compass", "#7b61ff"
        title = p[:42] if len(p) <= 42 else "Trip Planner"
        items = [
            {"id": "g1", "text": "Compare flight options & layovers", "done": False, "meta": "Step 1"},
            {"id": "g2", "text": "Shortlist hotels near center", "done": False, "meta": "Step 2"},
            {"id": "g3", "text": "Build day-by-day itinerary", "done": False, "meta": "Step 3"},
            {"id": "g4", "text": "Packing checklist & documents", "done": False, "meta": "Step 4"},
        ]
    elif any(k in low for k in ("shop", "deal", "price", "buy", "شراء", "عروض", "سعر")):
        kind, icon, accent = "deals", "tag", "#ffd166"
        title = p[:42] if len(p) <= 42 else "Deals & Price Watch"
        items = [
            {"id": "g1", "text": "Track lowest verified price", "done": False, "meta": "Watching"},
            {"id": "g2", "text": "Compare 3 reputable stores", "done": False, "meta": "Research"},
            {"id": "g3", "text": "Alert before checkout approval", "done": False, "meta": "Gate"},
        ]
    elif any(k in low for k in ("mood", "design", "inspo", "idea", "إلهام", "تصميم", "أفكار")):
        kind, icon, accent = "moodboard", "palette", "#ff6b9d"
        title = p[:42] if len(p) <= 42 else "Creative Mood Board"
        items = [
            {"id": "g1", "text": "Core visual direction & palette", "done": False, "meta": "Theme"},
            {"id": "g2", "text": "Reference links & screenshots", "done": False, "meta": "Refs"},
            {"id": "g3", "text": "Draft prototype concepts", "done": False, "meta": "Draft"},
        ]
    else:
        kind, icon, accent = "tracker", "sparkles", "#64FFDA"
        title = p[:42] if p else "Custom Space"
        items = [
            {"id": "g1", "text": f"Define milestone 1 for: {title[:30]}", "done": False, "meta": "Now"},
            {"id": "g2", "text": "Gather links, notes & references", "done": False, "meta": "Next"},
            {"id": "g3", "text": "Review progress with Nabdh", "done": False, "meta": "Check-in"},
        ]

    slug = _slugify(title)
    if (_spaces_dir() / f"{slug}.json").exists():
        slug = f"{slug}-{int(time.time()) % 10000}"

    space = save_space({
        "slug": slug,
        "title": title,
        "title_ar": title,
        "kind": kind,
        "icon": icon,
        "accent": accent,
        "pinned": True,
        "description": f"Built by Hayula Nabdh from: {p}" if p else "Custom interactive Space",
        "description_ar": f"تم إنشاؤه بواسطة هيولى نبض: {p}" if p else "مساحة تفاعلية مخصصة",
        "items": items,
    })
    record_activity("space_created", f"Built Space: {space['title']}", kind, status="ok", meta={"slug": slug})
    return space
