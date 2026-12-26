#!/usr/bin/env python3
"""Mid-day proactive watcher — runs periodically, alerts only on warn/urgent."""
from datetime import datetime, timezone

from nabdh.connectors import run_connectors
from nabdh.core import load_state, log, record_activity, save_state
from nabdh.watchers import run_watchers

STATE_KEY = "midday_last_check"
QUIET_HOURS_KEY = "quiet_hours"


def should_notify(findings: list) -> bool:
    return any(f.get("severity") in ("urgent", "warn") for f in findings)


def is_quiet_hour(state: dict) -> bool:
    quiet = state.get(QUIET_HOURS_KEY, [23, 7])
    if len(quiet) != 2:
        return False
    hour = datetime.now().hour
    start, end = quiet
    if start > end:
        return hour >= start or hour < end
    return start <= hour < end


def midday_check(config: dict, force: bool = False) -> dict:
    """Run a mid-day proactive pulse check."""
    state = load_state()

    if not force and is_quiet_hour(state):
        return {"notify": False, "reason": "quiet hours", "findings": [], "actionable": []}

    findings = run_watchers(config)
    findings.extend(run_connectors(config))
    actionable = [f for f in findings if f.get("needs_action") or f.get("severity") in ("urgent", "warn")]
    notify = should_notify(findings) and len(actionable) > 0

    state[STATE_KEY] = datetime.now(timezone.utc).isoformat()
    state["midday_last_findings"] = len(findings)
    state["midday_last_actionable"] = len(actionable)
    save_state(state)

    log(f"midday check: {len(findings)} findings, {len(actionable)} actionable, notify={notify}")
    record_activity(
        "midday_check",
        "Proactive pulse check",
        f"{len(findings)} findings · {len(actionable)} need attention",
        status="warn" if notify else "ok",
    )

    return {
        "notify": notify,
        "findings": findings,
        "actionable": actionable,
        "summary": f"{len(findings)} total, {len(actionable)} need attention",
    }


def format_alert(result: dict) -> str:
    lines = ["⚡ Hayula Nabdh (هيولى نبض) — Mid-day Pulse\n"]
    for f in result.get("actionable", [])[:10]:
        marker = "🚨" if f.get("severity") == "urgent" else "⚠️"
        lines.append(f"{marker} [{f.get('source', '?')}] {f.get('title', '?')}")
        lines.append(f"   {f.get('detail', '')}")
    if len(result.get("actionable", [])) > 10:
        lines.append(f"... and {len(result['actionable']) - 10} more")
    lines.append("\nFull check: nabdh watch")
    return "\n".join(lines)