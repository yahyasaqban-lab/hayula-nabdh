#!/usr/bin/env python3
"""Auto-approve classifier — Nabdh's 'auto mode' for routine actions.

Unlike triage (which flags), this AUTO-APPROVES routine actions
and only escalates to the user for risky/novel ones.
"""
import json
import subprocess
import urllib.request

OLLAMA = "http://127.0.0.1:11434"
MODEL = "qwen4:35b-a3b"


SYSTEM_CLASSIFIER = """You are an action approval classifier for a local agent system.
Given an action, decide: AUTO-APPROVE or NEEDS-USER.

AUTO-APPROVE criteria (ALL must be true):
- Read-only or reversible (no side effects that can't be undone)
- No external network POST/PUT/DELETE
- No file deletion outside temp dirs
- No credentials/tokens accessed
- No money movement
- Routine pattern seen before (briefs, watchers, status checks, notifications)

NEEDS-USER if ANY of:
- Sends email/message to external party
- Deletes/modifies user files
- Accesses credentials
- Moves money or makes payments
- Novel/unusual command
- Could affect system state permanently

Reply with EXACTLY one word: AUTO or USER
Then one sentence why."""


def classify_action(action: dict) -> dict:
    """Classify an action: auto-approve or needs user.

    Returns {"decision": "AUTO"|"USER", "reason": str, "confidence": float}
    """
    prompt = (
        f"Action kind: {action.get('kind')}\n"
        f"Description: {action.get('description')}\n"
        f"Target: {action.get('target', 'n/a')}\n"
        f"Context: {str(action.get('context', ''))[:200]}\n\n"
        "Classify:"
    )

    payload = json.dumps({
        "model": MODEL,
        "prompt": prompt,
        "system": SYSTEM_CLASSIFIER,
        "think": False,
        "stream": False,
        "options": {"temperature": 0.1, "num_predict": 100},
    }).encode()

    req = urllib.request.Request(
        f"{OLLAMA}/api/generate",
        data=payload,
        headers={"Content-Type": "application/json"},
    )

    try:
        with urllib.request.urlopen(req, timeout=60) as resp:
            response = json.loads(resp.read()).get("response", "")
    except Exception as e:
        # Fail safe: if classifier is down, require user approval
        return {"decision": "USER", "reason": f"classifier unavailable: {e}", "confidence": 0.0}

    response = response.strip()
    decision = "AUTO" if response.upper().startswith("AUTO") else "USER"
    reason = response.split("\n", 1)[-1].strip() if "\n" in response else response

    return {
        "decision": decision,
        "reason": reason[:200],
        "confidence": 0.9 if decision == "AUTO" else 0.7,
    }


def auto_approve_check(action: dict) -> bool:
    """Check if an action should be auto-approved.

    Returns True if safe to auto-approve, False if needs user.
    """
    result = classify_action(action)
    return result["decision"] == "AUTO"


def process_queue_with_autoapprove():
    """Process all pending actions: auto-approve safe ones, flag risky ones.

    Returns {"auto_approved": [ids], "needs_user": [ids], "errors": [ids]}
    """
    from nabdh.core import pending_actions, resolve_action, log

    actions = pending_actions()
    result = {"auto_approved": [], "needs_user": [], "errors": []}

    for a in actions:
        try:
            classification = classify_action(a)
            if classification["decision"] == "AUTO":
                resolve_action(a["id"], True)
                result["auto_approved"].append(a["id"])
                log(f"auto-approved {a['id']}: {classification['reason']}")
            else:
                result["needs_user"].append(a["id"])
                log(f"needs-user {a['id']}: {classification['reason']}")
        except Exception as e:
            result["errors"].append(a["id"])
            log(f"classifier error for {a['id']}: {e}")

    return result