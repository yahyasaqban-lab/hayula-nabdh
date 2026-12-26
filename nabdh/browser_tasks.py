#!/usr/bin/env python3
"""Browser task runner — long goals executed in background with Handoff protocol.

User hands a goal, Nabdh works in background, reports when done or when a
decision is needed. User can Take Over at any moment and Hand Back with notes.
"""
import json
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Optional

from nabdh.core import record_activity
from nabdh.paths import get_subpath


def _tasks_file() -> Path:
    return get_subpath("browser_tasks.jsonl")


def queue_browser_task(goal: str, context: str = "") -> str:
    """Queue a browser task for background execution."""
    task_id = f"bt-{int(time.time() * 1000)}"
    task = {
        "id": task_id,
        "goal": goal,
        "context": context,
        "status": "queued",
        "created_at": datetime.now(timezone.utc).isoformat(),
        "steps": [
            "Navigate to target sources",
            "Extract & verify key data",
            "Prepare summary or draft action",
            "Request approval before side effects",
        ],
        "result": None,
    }
    with open(_tasks_file(), "a", encoding="utf-8") as f:
        f.write(json.dumps(task, ensure_ascii=False) + "\n")
    record_activity("task_queued", f"Task queued: {goal[:60]}", context, status="info", meta={"task_id": task_id})
    return task_id


def get_task(task_id: str) -> Optional[dict]:
    tf = _tasks_file()
    if not tf.exists():
        return None
    for line in tf.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        t = json.loads(line)
        if t.get("id") == task_id:
            return t
    return None


def list_tasks(status: str | None = None) -> list:
    tf = _tasks_file()
    if not tf.exists():
        return []
    tasks = []
    for line in tf.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        t = json.loads(line)
        if status is None or t.get("status") == status:
            tasks.append(t)
    return list(reversed(tasks))


def update_task(task_id: str, **fields) -> bool:
    tf = _tasks_file()
    if not tf.exists():
        return False
    lines = tf.read_text(encoding="utf-8").splitlines()
    out = []
    found = False
    for line in lines:
        if not line.strip():
            continue
        t = json.loads(line)
        if t.get("id") == task_id:
            t.update(fields)
            t["updated_at"] = datetime.now(timezone.utc).isoformat()
            found = True
        out.append(json.dumps(t, ensure_ascii=False))
    tf.write_text("\n".join(out) + ("\n" if out else ""), encoding="utf-8")
    return found


def execute_browser_task(task_id: str) -> dict:
    task = get_task(task_id)
    if not task:
        return {"error": "task not found"}
    update_task(task_id, status="in_progress")
    plan = {
        "goal": task["goal"],
        "context": task.get("context", ""),
        "steps_planned": task.get("steps", []),
        "note": "Ready for Playwright MCP / Hayula Agents browser execution.",
    }
    update_task(task_id, status="needs_agent", plan=plan)
    return {"status": "needs_agent", "plan": plan}


def handoff_takeover(task_id: str) -> bool:
    """User takes over control of a running task."""
    ok = update_task(task_id, status="user_control", handed_off_at=datetime.now(timezone.utc).isoformat())
    if ok:
        record_activity("handoff_takeover", f"You took over task {task_id}", "", actor="user", status="warn")
    return ok


def handoff_return(task_id: str, notes: str = "") -> bool:
    """User hands control back to Nabdh."""
    ok = update_task(
        task_id,
        status="in_progress",
        handoff_notes=notes,
        handed_back_at=datetime.now(timezone.utc).isoformat(),
    )
    if ok:
        record_activity("handoff_return", f"Handed back task {task_id}", notes, actor="user", status="ok")
    return ok