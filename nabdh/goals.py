#!/usr/bin/env python3
"""Proactive Goals & Action Plans engine (Muse-style long-running goals)."""
import json
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Optional

from nabdh.core import record_activity
from nabdh.paths import get_subpath


def _goals_file() -> Path:
    return get_subpath("goals.json")


DEFAULT_GOALS = [
    {
        "id": "goal-morning-ops",
        "title": "Keep inbox, repos & Hayula tickets triaged daily",
        "title_ar": "فرز البريد والمستودعات وتذاكر هيولى يومياً",
        "cadence": "daily",
        "status": "active",
        "category": "work",
        "steps": [
            {"id": "s1", "title": "Poll Gitea, GitHub & RSS watchers", "done": True, "requires_approval": False},
            {"id": "s2", "title": "Summarize urgent findings into Morning Pulse", "done": True, "requires_approval": False},
            {"id": "s3", "title": "Draft follow-ups and queue for one-tap approval", "done": False, "requires_approval": True},
        ],
    },
    {
        "id": "goal-mobile-hub",
        "title": "Sync Hayula Stack services to mobile dashboard",
        "title_ar": "مزامنة خدمات منظومة هيولى مع واجهة الجوال",
        "cadence": "continuous",
        "status": "active",
        "category": "system",
        "steps": [
            {"id": "s1", "title": "Connect Local AI Studio (:8080) & Ollama (:11434)", "done": True, "requires_approval": False},
            {"id": "s2", "title": "Bridge Hayula Ticket (:9042) & Uta A2A (:8650)", "done": True, "requires_approval": False},
            {"id": "s3", "title": "Enable Cloudflare Tunnel for away-from-home access", "done": False, "requires_approval": True},
        ],
    },
]


def _load_all() -> list:
    gf = _goals_file()
    if gf.exists():
        try:
            data = json.loads(gf.read_text(encoding="utf-8"))
            if isinstance(data, list):
                return data
        except Exception:
            pass
    now = datetime.now(timezone.utc).isoformat()
    seeded = [{**g, "created_at": now, "updated_at": now} for g in DEFAULT_GOALS]
    _save_all(seeded)
    return seeded


def _save_all(goals: list):
    _goals_file().write_text(json.dumps(goals, indent=2, ensure_ascii=False), encoding="utf-8")


def _enrich(goal: dict) -> dict:
    steps = goal.get("steps", [])
    total = len(steps)
    done = sum(1 for s in steps if s.get("done"))
    return {
        **goal,
        "progress": int((done / total) * 100) if total else 0,
        "steps_done": done,
        "steps_total": total,
    }


def list_goals(status: str | None = None) -> list:
    goals = [_enrich(g) for g in _load_all()]
    if status:
        goals = [g for g in goals if g.get("status") == status]
    return goals


def create_goal(title: str, cadence: str = "once", category: str = "personal", steps: list | None = None) -> dict:
    goals = _load_all()
    now = datetime.now(timezone.utc).isoformat()
    gid = f"goal-{int(time.time() * 1000)}"
    if not steps:
        steps = [
            {"id": "s1", "title": f"Research & gather context for: {title[:45]}", "done": False, "requires_approval": False},
            {"id": "s2", "title": "Build actionable shortlist & recommendations", "done": False, "requires_approval": False},
            {"id": "s3", "title": "Prepare external action & request your approval", "done": False, "requires_approval": True},
        ]
    else:
        steps = [
            {
                "id": f"s{i + 1}",
                "title": s if isinstance(s, str) else s.get("title", ""),
                "done": False if isinstance(s, str) else bool(s.get("done", False)),
                "requires_approval": False if isinstance(s, str) else bool(s.get("requires_approval", False)),
            }
            for i, s in enumerate(steps)
        ]

    goal = {
        "id": gid,
        "title": title.strip(),
        "title_ar": title.strip(),
        "cadence": cadence if cadence in ("once", "daily", "weekly", "continuous") else "once",
        "status": "active",
        "category": category or "personal",
        "steps": steps,
        "created_at": now,
        "updated_at": now,
    }
    goals.insert(0, goal)
    _save_all(goals)
    record_activity("goal_created", f"New goal: {goal['title'][:60]}", f"Cadence: {goal['cadence']}", status="ok", meta={"goal_id": gid})
    return _enrich(goal)


def toggle_step(goal_id: str, step_id: str) -> Optional[dict]:
    goals = _load_all()
    for g in goals:
        if g.get("id") == goal_id:
            for s in g.get("steps", []):
                if s.get("id") == step_id:
                    s["done"] = not s.get("done", False)
                    break
            all_done = all(s.get("done") for s in g.get("steps", [])) if g.get("steps") else False
            g["status"] = "completed" if all_done else "active"
            g["updated_at"] = datetime.now(timezone.utc).isoformat()
            _save_all(goals)
            record_activity("goal_progress", f"Updated goal: {g['title'][:50]}", f"Status: {g['status']}", actor="user", status="ok")
            return _enrich(g)
    return None


def update_goal_status(goal_id: str, status: str) -> Optional[dict]:
    if status not in ("active", "paused", "completed"):
        raise ValueError("invalid status")
    goals = _load_all()
    for g in goals:
        if g.get("id") == goal_id:
            g["status"] = status
            g["updated_at"] = datetime.now(timezone.utc).isoformat()
            _save_all(goals)
            return _enrich(g)
    return None


def delete_goal(goal_id: str) -> bool:
    goals = _load_all()
    new_goals = [g for g in goals if g.get("id") != goal_id]
    if len(new_goals) == len(goals):
        return False
    _save_all(new_goals)
    return True
