#!/usr/bin/env python3
"""Connectors — local-first integrations with Muse-style granular permissions.

Tokens live in ~/.nabdh/connectors/<name>.token (chmod 600, never sent to any cloud).
Permissions live in ~/.nabdh/connectors/permissions.json:
  - "read_only": can watch/fetch only (default)
  - "ask": can propose actions, requires one-tap approval
  - "auto": routine actions allowed automatically (still subject to safety guard)
"""
import json
import subprocess
import urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Optional

from nabdh.paths import get_dir

VALID_MODES = ("read_only", "ask", "auto")

CATALOG = [
    {"name": "rss", "label": "RSS Feeds", "label_ar": "خلاصات RSS", "icon": "rss", "needs_token": False, "desc": "Monitor blogs, news & changelogs"},
    {"name": "gitea", "label": "Hayula Gitea", "label_ar": "جيتيا هيولى", "icon": "git", "needs_token": True, "desc": "Watch issues, PRs & repo stars"},
    {"name": "github", "label": "GitHub", "label_ar": "جيت هاب", "icon": "code", "needs_token": True, "desc": "Unread notifications & PR reviews"},
    {"name": "gmail", "label": "Gmail", "label_ar": "البريد (Gmail)", "icon": "mail", "needs_token": True, "desc": "Important unread inbox triage"},
    {"name": "calendar", "label": "Calendar", "label_ar": "التقويم", "icon": "calendar", "needs_token": True, "desc": "Upcoming events & conflict alerts"},
    {"name": "telegram", "label": "Telegram", "label_ar": "تيليجرام", "icon": "send", "needs_token": True, "desc": "Push alerts & remote approve buttons"},
    {"name": "whatsapp", "label": "WhatsApp Bridge", "label_ar": "جسر واتساب", "icon": "chat", "needs_token": True, "desc": "Message Nabdh from WhatsApp"},
    {"name": "huggingface", "label": "Hugging Face", "label_ar": "هاجينج فيس", "icon": "cpu", "needs_token": False, "desc": "Track org model updates"},
]


def _connectors_dir() -> Path:
    return get_dir("connectors")


def _perms_file() -> Path:
    return _connectors_dir() / "permissions.json"


def _load_perms() -> dict:
    pf = _perms_file()
    if pf.exists():
        try:
            return json.loads(pf.read_text(encoding="utf-8"))
        except Exception:
            pass
    return {}


def _save_perms(perms: dict):
    _perms_file().write_text(json.dumps(perms, indent=2), encoding="utf-8")


def _load_token(name: str) -> Optional[str]:
    token_file = _connectors_dir() / f"{name}.token"
    if token_file.exists():
        return token_file.read_text(encoding="utf-8").strip()
    return None


def _save_token(name: str, token: str, mode: str = "ask"):
    """Save a connector token (chmod 600) and record its permission mode."""
    safe_name = "".join(c for c in name.lower().strip() if c.isalnum() or c in "-_")
    if not safe_name:
        raise ValueError("invalid connector name")
    token_file = _connectors_dir() / f"{safe_name}.token"
    token_file.write_text(token.strip(), encoding="utf-8")
    try:
        token_file.chmod(0o600)
    except OSError:
        pass
    if mode not in VALID_MODES:
        mode = "ask"
    perms = _load_perms()
    perms[safe_name] = {
        "mode": mode,
        "enabled": True,
        "updated_at": datetime.now(timezone.utc).isoformat(),
    }
    _save_perms(perms)


def set_connector_permission(name: str, mode: str | None = None, enabled: bool | None = None) -> dict:
    """Update a connector's permission mode (`read_only` | `ask` | `auto`) or enabled flag."""
    safe_name = "".join(c for c in name.lower().strip() if c.isalnum() or c in "-_")
    perms = _load_perms()
    entry = perms.get(safe_name, {"mode": "read_only", "enabled": True})
    if mode is not None:
        if mode not in VALID_MODES:
            raise ValueError(f"mode must be one of {VALID_MODES}")
        entry["mode"] = mode
    if enabled is not None:
        entry["enabled"] = bool(enabled)
    entry["updated_at"] = datetime.now(timezone.utc).isoformat()
    perms[safe_name] = entry
    _save_perms(perms)
    return {"name": safe_name, **entry}


def revoke_connector(name: str) -> bool:
    """One-tap revoke: delete stored token and disable connector."""
    safe_name = "".join(c for c in name.lower().strip() if c.isalnum() or c in "-_")
    token_file = _connectors_dir() / f"{safe_name}.token"
    removed = False
    if token_file.exists():
        token_file.unlink()
        removed = True
    perms = _load_perms()
    if safe_name in perms:
        del perms[safe_name]
        _save_perms(perms)
        removed = True
    return removed


def list_connectors() -> list:
    """List configured connector names (legacy compatibility)."""
    return sorted(f.stem for f in _connectors_dir().glob("*.token"))


def list_connectors_detailed() -> list:
    """Return full connector catalog with configured status & permission modes."""
    configured = set(list_connectors())
    perms = _load_perms()
    known = {c["name"] for c in CATALOG}
    rows = []
    for item in CATALOG:
        name = item["name"]
        has_tok = name in configured
        p = perms.get(name, {})
        rows.append({
            **item,
            "connected": has_tok or (not item["needs_token"]),
            "has_token": has_tok,
            "mode": p.get("mode", "read_only" if not item["needs_token"] else "ask"),
            "enabled": p.get("enabled", True),
            "updated_at": p.get("updated_at"),
        })
    for extra in sorted(configured - known):
        p = perms.get(extra, {})
        rows.append({
            "name": extra,
            "label": extra.title(),
            "label_ar": extra.title(),
            "icon": "plug",
            "needs_token": True,
            "desc": "Custom local connector",
            "connected": True,
            "has_token": True,
            "mode": p.get("mode", "ask"),
            "enabled": p.get("enabled", True),
            "updated_at": p.get("updated_at"),
        })
    return rows


# ── RSS Connector ──────────────────────────────────────────

def watch_rss(config: dict) -> list:
    """Watch RSS feeds for new items in last 24h."""
    feeds = config.get("rss_feeds", [])
    findings = []
    cutoff = datetime.now(timezone.utc) - timedelta(hours=24)

    for feed_url in feeds:
        try:
            req = urllib.request.Request(feed_url, headers={"User-Agent": "Hayula-Nabdh/1.0"})
            with urllib.request.urlopen(req, timeout=15) as resp:
                tree = ET.parse(resp)
            root = tree.getroot()
            ns = {"atom": "http://www.w3.org/2005/Atom", "rdf": "http://www.w3.org/1999/02/22-rdf-syntax-ns#"}
            items = (
                root.findall(".//item")
                or root.findall(".//atom:entry", ns)
                or root.findall(".//{http://www.w3.org/1999/02/22-rdf-syntax-ns#}item")
            )
            for item in items[:10]:
                title_el = item.find("title") or item.find("atom:title", ns)
                date_el = item.find("pubDate") or item.find("atom:updated", ns) or item.find("atom:published", ns)
                title = title_el.text if title_el is not None else "?"
                date_str = date_el.text if date_el is not None else ""
                try:
                    dt = datetime.fromisoformat(date_str.replace("Z", "+00:00"))
                    if dt < cutoff:
                        continue
                except (ValueError, AttributeError):
                    pass
                host = feed_url.split("/")[2] if "://" in feed_url else feed_url[:30]
                findings.append({
                    "source": f"rss:{host}",
                    "title": (title or "?")[:100],
                    "detail": date_str[:20] if date_str else "no date",
                    "needs_action": False,
                    "severity": "info",
                })
        except Exception as e:
            findings.append({
                "source": "rss",
                "title": f"Feed error: {feed_url[:50]}",
                "detail": str(e)[:100],
                "needs_action": False,
                "severity": "warn",
            })
    return findings


def watch_gmail(config: dict) -> list:
    token = _load_token("gmail")
    if not token:
        return [{"source": "gmail", "title": "Not connected", "detail": "Add Gmail token in Connectors", "needs_action": False, "severity": "info"}]
    try:
        r = subprocess.run(
            ["curl", "-s", "--max-time", "15", "-H", f"Authorization: Bearer {token}",
             "https://gmail.googleapis.com/gmail/v1/users/me/messages?q=is:unread+is:important&maxResults=5"],
            capture_output=True, text=True, timeout=20,
        )
        data = json.loads(r.stdout)
        if "error" in data:
            return [{"source": "gmail", "title": "API error", "detail": data["error"].get("message", "?")[:100], "needs_action": False, "severity": "warn"}]
        msgs = data.get("messages", [])
        if not msgs:
            return [{"source": "gmail", "title": "No unread important emails", "detail": "Inbox clear", "needs_action": False, "severity": "info"}]
        return [{"source": "gmail", "title": f"{len(msgs)} unread important email(s)", "detail": "Check Gmail", "needs_action": True, "severity": "warn"}]
    except Exception as e:
        return [{"source": "gmail", "title": "Error", "detail": str(e)[:100], "needs_action": False, "severity": "warn"}]


def watch_calendar(config: dict) -> list:
    token = _load_token("calendar")
    if not token:
        return [{"source": "calendar", "title": "Not connected", "detail": "Add Calendar token in Connectors", "needs_action": False, "severity": "info"}]
    now = datetime.now(timezone.utc)
    time_min = now.isoformat()
    time_max = (now + timedelta(hours=24)).isoformat()
    try:
        r = subprocess.run(
            ["curl", "-s", "--max-time", "15", "-H", f"Authorization: Bearer {token}",
             f"https://www.googleapis.com/calendar/v3/calendars/primary/events?timeMin={time_min}&timeMax={time_max}&singleEvents=true&orderBy=startTime"],
            capture_output=True, text=True, timeout=20,
        )
        data = json.loads(r.stdout)
        if "error" in data:
            return [{"source": "calendar", "title": "API error", "detail": data["error"].get("message", "?")[:100], "needs_action": False, "severity": "warn"}]
        events = data.get("items", [])
        if not events:
            return [{"source": "calendar", "title": "No events in next 24h", "detail": "Schedule clear", "needs_action": False, "severity": "info"}]
        findings = []
        for ev in events[:5]:
            start = ev.get("start", {}).get("dateTime", ev.get("start", {}).get("date", "?"))
            findings.append({
                "source": "calendar",
                "title": ev.get("summary", "Untitled")[:80],
                "detail": f"starts {start[:16]}",
                "needs_action": False,
                "severity": "info",
            })
        return findings
    except Exception as e:
        return [{"source": "calendar", "title": "Error", "detail": str(e)[:100], "needs_action": False, "severity": "warn"}]


def watch_github(config: dict) -> list:
    token = _load_token("github")
    if not token:
        return []
    try:
        r = subprocess.run(
            ["curl", "-s", "--max-time", "15", "-H", f"Authorization: token {token}",
             "https://api.github.com/notifications?all=false&per_page=10"],
            capture_output=True, text=True, timeout=20,
        )
        notifs = json.loads(r.stdout)
        if not isinstance(notifs, list):
            return []
        return [
            {
                "source": "github",
                "title": f"{n.get('repository', {}).get('full_name', '?')}: {n.get('subject', {}).get('title', '?')[:60]}",
                "detail": n.get("reason", "?"),
                "needs_action": n.get("reason") in ("mention", "review_requested", "assign"),
                "severity": "warn" if n.get("reason") in ("mention", "review_requested") else "info",
            }
            for n in notifs[:5]
        ]
    except Exception:
        return []


CONNECTOR_WATCHERS = {
    "rss": watch_rss,
    "gmail": watch_gmail,
    "calendar": watch_calendar,
    "github": watch_github,
}


def run_connectors(config: dict, enabled: list | None = None) -> list:
    """Run all configured and enabled connectors."""
    findings = []
    perms = _load_perms()
    to_run = enabled or []
    if not to_run:
        if config.get("rss_feeds"):
            to_run.append("rss")
        for name in list_connectors():
            if name in CONNECTOR_WATCHERS:
                to_run.append(name)
    for name in to_run:
        if not perms.get(name, {}).get("enabled", True):
            continue
        fn = CONNECTOR_WATCHERS.get(name)
        if fn:
            try:
                findings.extend(fn(config))
            except Exception as e:
                findings.append({"source": name, "title": "Connector crashed", "detail": str(e)[:100], "needs_action": False, "severity": "warn"})
    return findings