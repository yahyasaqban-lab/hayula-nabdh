#!/usr/bin/env python3
"""Hayula Agent Network & Ticket Bridge (Muse Network equivalent for HayulaLab).

Connects Hayula Nabdh to the local Hayula ecosystem and trusted peer agents:
  - Hayula Ticket (:9042)   — multi-department agent tickets (with local fallback store)
  - Hayula Agents (:5050)   — autonomous Arabic-first agent dashboard
  - Uta Agent (:8765)       — coding agent API / Web IDE
  - Uta A2A (:8650)         — Agent-to-Agent protocol peer
  - Local AI Studio (:8080) — offline GGUF + Vision OpenAI-compatible runtime
  - Ollama (:11434)         — local LLM runner
  - Trusted Peer Agents     — user-configured Nabdh / A2A peer URLs
"""
import json
import os
import socket
import time
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

from nabdh.core import record_activity
from nabdh.paths import get_subpath

STACK_NODES = [
    {
        "id": "local-ai-studio",
        "name": "Local AI Studio",
        "name_ar": "استوديو الذكاء المحلي",
        "role": "Offline GGUF + Vision Runtime",
        "host": "127.0.0.1",
        "port": 8080,
        "url": os.environ.get("HAYULA_STUDIO_URL", "http://127.0.0.1:8080"),
        "badge": "LLM",
    },
    {
        "id": "ollama",
        "name": "Ollama",
        "name_ar": "أولاما",
        "role": "Local Model Runner",
        "host": "127.0.0.1",
        "port": 11434,
        "url": os.environ.get("NABDH_OLLAMA_URL", "http://127.0.0.1:11434"),
        "badge": "LLM",
    },
    {
        "id": "hayula-agents",
        "name": "Hayula Agents",
        "name_ar": "وكلاء هيولى",
        "role": "Parallel Sub-Agent Runner",
        "host": "127.0.0.1",
        "port": 5050,
        "url": os.environ.get("HAYULA_AGENTS_URL", "http://127.0.0.1:5050"),
        "badge": "AGENT",
    },
    {
        "id": "uta-api",
        "name": "Uta Coding Agent",
        "name_ar": "أوتا للبرمجة",
        "role": "22 Coding & Git Tools",
        "host": "127.0.0.1",
        "port": 8765,
        "url": os.environ.get("HAYULA_UTA_URL", "http://127.0.0.1:8765"),
        "badge": "CODE",
    },
    {
        "id": "uta-a2a",
        "name": "Uta A2A Mesh",
        "name_ar": "شبكة أوتا A2A",
        "role": "Agent-to-Agent Coordinator",
        "host": "127.0.0.1",
        "port": 8650,
        "url": os.environ.get("HAYULA_A2A_URL", "http://127.0.0.1:8650"),
        "badge": "A2A",
    },
    {
        "id": "hayula-ticket",
        "name": "Hayula Ticket",
        "name_ar": "تذاكر هيولى",
        "role": "11-Department Agent Ticketing",
        "host": "127.0.0.1",
        "port": 9042,
        "url": os.environ.get("HAYULA_TICKET_URL", "http://127.0.0.1:9042"),
        "badge": "OPS",
    },
]

TICKET_DEPARTMENTS = [
    {"id": "ceo", "label": "🏢 CEO", "label_ar": "🏢 الإدارة"},
    {"id": "dev", "label": "💻 Dev", "label_ar": "💻 التطوير"},
    {"id": "research", "label": "🔬 Research", "label_ar": "🔬 الأبحاث"},
    {"id": "marketing", "label": "📣 Marketing", "label_ar": "📣 التسويق"},
    {"id": "trading", "label": "📈 Trading", "label_ar": "📈 التداول"},
    {"id": "bounty", "label": "🐛 Bug Bounty", "label_ar": "🐛 الثغرات"},
    {"id": "mesh", "label": "🕸️ Agent Mesh", "label_ar": "🕸️ شبكة الوكلاء"},
]


def _peers_file() -> Path:
    return get_subpath("peers.json")


def _local_tickets_file() -> Path:
    return get_subpath("tickets.json")


def _tcp_alive(host: str, port: int, timeout: float = 0.25) -> bool:
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except OSError:
        return False


def probe_stack() -> list:
    """Fast probe of all local Hayula Stack nodes."""
    out = []
    for node in STACK_NODES:
        online = _tcp_alive(node["host"], node["port"])
        out.append({**node, "online": online})
    return out


def list_peers() -> list:
    pf = _peers_file()
    if pf.exists():
        try:
            return json.loads(pf.read_text(encoding="utf-8"))
        except Exception:
            pass
    return []


def add_peer(name: str, url: str, role: str = "Trusted Peer Agent", token: str = "") -> dict:
    peers = list_peers()
    peer = {
        "id": f"peer-{int(time.time() * 1000)}",
        "name": name.strip(),
        "url": url.strip().rstrip("/"),
        "role": role.strip() or "Trusted Peer Agent",
        "has_token": bool(token.strip()),
        "added_at": datetime.now(timezone.utc).isoformat(),
    }
    peers.append(peer)
    _peers_file().write_text(json.dumps(peers, indent=2, ensure_ascii=False), encoding="utf-8")
    record_activity("peer_added", f"Connected peer agent: {peer['name']}", peer["url"], status="ok")
    return peer


def remove_peer(peer_id: str) -> bool:
    peers = list_peers()
    remaining = [p for p in peers if p.get("id") != peer_id]
    if len(remaining) == len(peers):
        return False
    _peers_file().write_text(json.dumps(remaining, indent=2, ensure_ascii=False), encoding="utf-8")
    return True


# ── Hayula Ticket Bridge (:9042 with local fallback) ───────

def _ticket_base() -> str:
    return os.environ.get("HAYULA_TICKET_URL", "http://127.0.0.1:9042").rstrip("/")


def _ticket_token() -> str:
    return os.environ.get("HAYULA_TICKET_TOKEN", "ceo:ceo2026")


def _load_local_tickets() -> list:
    tf = _local_tickets_file()
    if tf.exists():
        try:
            return json.loads(tf.read_text(encoding="utf-8"))
        except Exception:
            pass
    now = datetime.now(timezone.utc).isoformat()
    seeded = [
        {
            "id": "TKT-NABDH-001",
            "author": "💻 Dev",
            "user": "dev",
            "title": "Verify mobile PWA widgets & voice avatar",
            "desc": "Test responsive layout in Arabic RTL and English on phone viewport.",
            "severity": "high",
            "status": "open",
            "created": now,
            "source": "local",
        },
        {
            "id": "TKT-NABDH-002",
            "author": "🕸️ Agent Mesh",
            "user": "mesh",
            "title": "Sync Uta A2A and Hayula Agents status",
            "desc": "Keep live health badges inside the Agent Network widget.",
            "severity": "info",
            "status": "in_progress",
            "created": now,
            "source": "local",
        },
    ]
    tf.write_text(json.dumps(seeded, indent=2, ensure_ascii=False), encoding="utf-8")
    return seeded


def _save_local_tickets(tickets: list):
    _local_tickets_file().write_text(json.dumps(tickets, indent=2, ensure_ascii=False), encoding="utf-8")


def list_tickets() -> dict:
    """Fetch tickets from live Hayula Ticket (:9042), falling back to local Nabdh store."""
    if _tcp_alive("127.0.0.1", 9042, timeout=0.25):
        try:
            req = urllib.request.Request(
                f"{_ticket_base()}/api/tickets",
                headers={"Authorization": f"Bearer {_ticket_token()}"},
            )
            with urllib.request.urlopen(req, timeout=2.0) as resp:
                remote_tickets = json.loads(resp.read())
                if isinstance(remote_tickets, list):
                    return {"live": True, "tickets": list(reversed(remote_tickets[-30:])), "departments": TICKET_DEPARTMENTS}
        except Exception:
            pass
    return {"live": False, "tickets": _load_local_tickets(), "departments": TICKET_DEPARTMENTS}


def create_ticket(title: str, desc: str = "", severity: str = "info", dept: str = "dev") -> dict:
    """Create a ticket on live Hayula Ticket (:9042) or local fallback store."""
    severity = severity if severity in ("critical", "high", "info") else "info"
    dept_info = next((d for d in TICKET_DEPARTMENTS if d["id"] == dept), TICKET_DEPARTMENTS[1])

    if _tcp_alive("127.0.0.1", 9042, timeout=0.25):
        try:
            payload = json.dumps({"title": title, "desc": desc, "severity": severity}).encode()
            req = urllib.request.Request(
                f"{_ticket_base()}/api/tickets",
                data=payload,
                headers={
                    "Authorization": f"Bearer {_ticket_token()}",
                    "Content-Type": "application/json",
                },
            )
            with urllib.request.urlopen(req, timeout=2.5) as resp:
                tkt = json.loads(resp.read())
                record_activity("ticket_created", f"Ticket: {title[:55]}", f"Hayula Ticket ({dept})", status="info")
                return {"live": True, "ticket": tkt}
        except Exception:
            pass

    tickets = _load_local_tickets()
    tkt = {
        "id": f"TKT-{datetime.now().strftime('%Y%m%d-%H%M%S')}-{dept}",
        "author": dept_info["label"],
        "user": dept,
        "title": title.strip(),
        "desc": desc.strip(),
        "severity": severity,
        "status": "open",
        "created": datetime.now(timezone.utc).isoformat(),
        "source": "local",
    }
    tickets.insert(0, tkt)
    _save_local_tickets(tickets)
    record_activity("ticket_created", f"Ticket: {tkt['title'][:55]}", f"Local queue ({dept})", status="info")
    return {"live": False, "ticket": tkt}


def update_ticket_status(ticket_id: str, status: str) -> dict:
    if status not in ("open", "in_progress", "closed"):
        raise ValueError("invalid ticket status")
    if _tcp_alive("127.0.0.1", 9042, timeout=0.25):
        try:
            payload = json.dumps({"status": status}).encode()
            req = urllib.request.Request(
                f"{_ticket_base()}/api/tickets/{ticket_id}/status",
                data=payload,
                headers={
                    "Authorization": f"Bearer {_ticket_token()}",
                    "Content-Type": "application/json",
                },
            )
            with urllib.request.urlopen(req, timeout=2.5) as resp:
                return {"live": True, "ticket": json.loads(resp.read())}
        except Exception:
            pass

    tickets = _load_local_tickets()
    for t in tickets:
        if t.get("id") == ticket_id:
            t["status"] = status
            _save_local_tickets(tickets)
            return {"live": False, "ticket": t}
    return {"error": "not found"}
