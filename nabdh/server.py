#!/usr/bin/env python3
"""Hayula Nabdh (هيولى نبض) GUI & Mobile PWA server — stdlib HTTP backend.

Serves:
  - Mobile-first PWA + Desktop Dashboard at /
  - Full Duet + Muse + Hayula Network REST API under /api/*
  - OpenAI-compatible /v1/chat/completions and /v1/models
"""
import json
import os
import subprocess
import sys
import threading
import time
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, unquote, urlparse

sys.path.insert(0, str(Path(__file__).parent.parent))

from nabdh import (
    __version__,
    auth,
    auto_approve,
    brief,
    browser_tasks,
    connectors,
    core,
    ddns,
    executor,
    goals,
    midday,
    network,
    osbridge,
    profile,
    remote,
    safety,
    screen,
    security,
    spaces,
    tunnel,
    watchers,
)
from nabdh.paths import get_home

STATIC_DIR = Path(__file__).parent / "web"
DEFAULT_PORT = 8777

MIME_TYPES = {
    ".html": "text/html; charset=utf-8",
    ".js": "application/javascript; charset=utf-8",
    ".css": "text/css; charset=utf-8",
    ".json": "application/json; charset=utf-8",
    ".webmanifest": "application/manifest+json; charset=utf-8",
    ".svg": "image/svg+xml",
    ".png": "image/png",
    ".ico": "image/x-icon",
}


LOOPBACK_HOSTS = {"127.0.0.1", "::1", "localhost"}
WILDCARD_HOSTS = {"0.0.0.0", "::", ""}


def is_loopback_host(host: str) -> bool:
    return (host or "").strip().lower() in LOOPBACK_HOSTS


def detect_lan_ip() -> str | None:
    """Detect the primary private RFC1918 LAN IPv4 address (never returns 0.0.0.0)."""
    import ipaddress
    import socket as _sock

    try:
        with _sock.socket(_sock.AF_INET, _sock.SOCK_DGRAM) as s:
            s.connect(("1.1.1.1", 80))
            ip = s.getsockname()[0]
        addr = ipaddress.ip_address(ip)
        if addr.is_private and not addr.is_loopback:
            return ip
    except Exception:
        pass
    return None


def _is_allowed_origin(origin: str) -> bool:
    if not origin:
        return False
    parsed = urlparse(origin)
    if parsed.hostname in LOOPBACK_HOSTS:
        return True
    extra = {o.strip() for o in os.environ.get("NABDH_ALLOWED_ORIGINS", "").split(",") if o.strip()}
    return origin in extra


def load_config() -> dict:
    cfg_path = get_home() / "config.json"
    if cfg_path.exists():
        try:
            return json.loads(cfg_path.read_text(encoding="utf-8"))
        except Exception:
            pass
    token_path = Path.home() / ".config" / "hayula" / "gitea_token"
    token = token_path.read_text(encoding="utf-8").strip() if token_path.exists() else ""
    return {"gitea_token": token, "hf_org": "hayulalab", "rss_feeds": []}


class NabdhHandler(BaseHTTPRequestHandler):
    """HTTP request handler for Hayula Nabdh."""

    def log_message(self, fmt, *args):
        pass

    def _cors_headers(self):
        origin = self.headers.get("Origin", "")
        if _is_allowed_origin(origin):
            self.send_header("Access-Control-Allow-Origin", origin)
            self.send_header("Vary", "Origin")
            self.send_header("Access-Control-Allow-Methods", "GET, POST, DELETE, OPTIONS")
            self.send_header("Access-Control-Allow-Headers", "Content-Type, X-API-Key, Authorization")

    def _send_json(self, data, status: int = 200):
        body = json.dumps(data, ensure_ascii=False, default=str).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self._cors_headers()
        self.end_headers()
        self.wfile.write(body)

    def _send_file(self, path: Path, ctype: str):
        try:
            resolved = path.resolve()
            if not str(resolved).startswith(str(STATIC_DIR.resolve())):
                return self._send_json({"error": "forbidden"}, 403)
            body = resolved.read_bytes()
            self.send_response(200)
            self.send_header("Content-Type", ctype)
            self.send_header("Content-Length", str(len(body)))
            if path.name == "sw.js":
                self.send_header("Service-Worker-Allowed", "/")
            self.end_headers()
            self.wfile.write(body)
        except FileNotFoundError:
            self._send_json({"error": "not found"}, 404)

    def _read_body(self) -> dict:
        length = int(self.headers.get("Content-Length", 0))
        if length <= 0:
            return {}
        try:
            return json.loads(self.rfile.read(length).decode("utf-8"))
        except Exception:
            return {}

    def _client_ip(self) -> str:
        peer_ip = self.client_address[0]
        # Only trust CF-Connecting-IP when proxied through a local tunnel on loopback
        if is_loopback_host(peer_ip) and self.headers.get("CF-Connecting-IP"):
            return self.headers.get("CF-Connecting-IP").strip()
        return peer_ip

    def _check_security(self, path: str, qs: dict, method: str) -> bool:
        client_ip = self._client_ip()
        is_remote = not is_loopback_host(client_ip)
        public_paths = {"/", "/index.html", "/manifest.webmanifest", "/sw.js", "/api/auth/status"}
        if path.startswith("/static/") or path in public_paths:
            return True

        if path.startswith("/api/") and not path.startswith("/api/auth/"):
            if security.is_banned(client_ip):
                self._send_json({"error": "banned", "hint": "Contact admin to unban"}, 403)
                return False

        # Never permit unauthenticated remote/LAN/tunnel traffic, even if NABDH_NO_AUTH=1
        server_requires_auth = bool(getattr(self.server, "require_auth", False))
        must_auth = is_remote or server_requires_auth or auth.auth_enabled()
        provided_key = auth.extract_key(self.headers, qs)

        if must_auth:
            keys = auth._load_keys()
            if not keys:
                security.audit(client_ip, method, path, 403)
                self._send_json({"error": "remote_auth_required", "hint": "Generate an API key before exposing Nabdh off localhost"}, 403)
                return False
            if not provided_key or not auth.authenticate(provided_key, require_key=True):
                security.record_auth_failure(client_ip)
                security.audit(client_ip, method, path, 401)
                self._send_json({"error": "unauthorized", "hint": "Set X-API-Key header or ?api_key=***"}, 401)
                return False

        is_chat = path in ("/api/chat", "/v1/chat/completions")
        allowed, retry = security.check_rate_limit(client_ip, is_chat=is_chat)
        if not allowed:
            security.audit(client_ip, method, path, 429)
            self._send_json({"error": "rate limited", "retry_after": retry}, 429)
            return False

        if method != "GET":
            security.audit(client_ip, method, path, 200, key_name=provided_key[:12] if provided_key else "")
        return True

    def do_OPTIONS(self):
        self.send_response(204)
        self._cors_headers()
        self.end_headers()

    def do_GET(self):
        parsed = urlparse(self.path)
        path = parsed.path
        qs = parse_qs(parsed.query)

        if not self._check_security(path, qs, "GET"):
            return

        # Static PWA & Dashboard files
        if path in ("/", "/index.html"):
            return self._send_file(STATIC_DIR / "index.html", MIME_TYPES[".html"])
        if path == "/manifest.webmanifest":
            return self._send_file(STATIC_DIR / "manifest.webmanifest", MIME_TYPES[".webmanifest"])
        if path == "/sw.js":
            return self._send_file(STATIC_DIR / "sw.js", MIME_TYPES[".js"])
        if path.startswith("/static/"):
            rel = path[len("/static/"):]
            ext = Path(rel).suffix.lower()
            return self._send_file(STATIC_DIR / rel, MIME_TYPES.get(ext, "application/octet-stream"))

        try:
            if path == "/api/auth/status":
                enabled = bool(getattr(self.server, "require_auth", False) or auth.auth_enabled())
                return self._send_json({"enabled": enabled, "version": __version__})
            if path == "/api/bootstrap":
                return self._send_json(api_bootstrap())
            if path == "/api/status":
                return self._send_json(api_status())
            if path == "/api/platform":
                return self._send_json(osbridge.platform_info())
            if path == "/api/profile":
                return self._send_json(profile.load_profile())
            if path == "/api/activity":
                limit = int(qs.get("limit", ["30"])[0])
                return self._send_json({"activity": core.list_activity(limit)})
            if path == "/api/spaces":
                pinned_only = qs.get("pinned", ["0"])[0] in ("1", "true")
                return self._send_json({"spaces": spaces.list_spaces(pinned_only=pinned_only)})
            if path.startswith("/api/spaces/"):
                slug = unquote(path[len("/api/spaces/"):].strip("/"))
                sp = spaces.get_space(slug)
                return self._send_json({"space": sp}) if sp else self._send_json({"error": "not found"}, 404)
            if path == "/api/goals":
                st = qs.get("status", [None])[0]
                return self._send_json({"goals": goals.list_goals(st)})
            if path == "/api/network":
                return self._send_json({"stack": network.probe_stack(), "peers": network.list_peers()})
            if path == "/api/tickets":
                return self._send_json(network.list_tickets())
            if path == "/api/watch":
                config = load_config()
                findings = watchers.run_watchers(config) + connectors.run_connectors(config)
                core.record_activity("watch_run", f"Watchers scanned ({len(findings)} findings)", "", status="info")
                return self._send_json({"findings": findings})
            if path == "/api/brief":
                config = load_config()
                lang = qs.get("lang", [profile.load_profile().get("language", "en")])[0]
                findings = watchers.run_watchers(config) + connectors.run_connectors(config)
                text = brief.generate_brief(findings, lang=lang)
                st = core.load_state()
                st["last_brief"] = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
                st["last_brief_text"] = text
                core.save_state(st)
                core.record_activity("brief_generated", "Morning Pulse Brief generated", f"{len(findings)} findings", status="ok")
                return self._send_json({"brief": text, "findings_count": len(findings)})
            if path == "/api/midday":
                config = load_config()
                return self._send_json(midday.midday_check(config, force="force" in qs))
            if path == "/api/screen":
                question = qs.get("q", [None])[0]
                return self._send_json(screen.get_screen_state(question))
            if path == "/api/screen-status":
                return self._send_json(screen.check_permission_status())
            if path == "/api/pending":
                return self._send_json({"actions": core.pending_actions()})
            if path == "/api/tasks":
                status_filter = qs.get("status", [None])[0]
                return self._send_json({"tasks": browser_tasks.list_tasks(status_filter)})
            if path == "/api/safety":
                text = qs.get("text", [""])[0]
                findings = safety.scan_text(text)
                safe_text, _ = safety.filter_outbound(text) if findings else (text, [])
                return self._send_json({"findings": findings, "safe_text": safe_text})
            if path == "/api/connectors":
                return self._send_json({
                    "connectors": connectors.list_connectors(),
                    "detailed": connectors.list_connectors_detailed(),
                })
            if path == "/api/rules":
                state = core.load_state()
                return self._send_json({"rules": state.get("standing_rules", [])})
            if path == "/api/executors":
                return self._send_json({"executors": executor.list_executors()})
            if path == "/api/security/bans":
                bans = dict(security._bans)
                return self._send_json({"bans": {ip: {"expires": exp} for ip, exp in bans.items()}})
            if path == "/api/security/audit":
                return self._send_json({"audit": security.recent_audit(40)})
            if path == "/v1/models":
                return self._send_json(api_models())
            if path == "/api/ddns/status":
                config = ddns.load_config()
                return self._send_json({
                    "configured": bool(config),
                    "hostname": config.get("hostname", ""),
                    "provider": config.get("provider", ""),
                    "last_update": config.get("last_update"),
                    "last_ip": config.get("last_ip"),
                })
        except Exception as e:
            return self._send_json({"error": str(e)}, 500)

        self._send_json({"error": "not found"}, 404)

    def do_POST(self):
        parsed = urlparse(self.path)
        path = parsed.path
        qs = parse_qs(parsed.query)
        body = self._read_body()

        if not self._check_security(path, qs, "POST"):
            return

        try:
            # Approvals
            if path.startswith("/api/approve/"):
                action_id = unquote(path[len("/api/approve/"):])
                ok = core.resolve_action(action_id, True)
                return self._send_json({"ok": ok, "id": action_id})
            if path.startswith("/api/reject/"):
                action_id = unquote(path[len("/api/reject/"):])
                ok = core.resolve_action(action_id, False)
                return self._send_json({"ok": ok, "id": action_id})

            # Actions & Browser Tasks + Handoff
            if path == "/api/act":
                return self._send_json(api_act(body))
            if path == "/api/task":
                goal = body.get("goal", "").strip()
                if not goal:
                    return self._send_json({"error": "goal required"}, 400)
                task_id = browser_tasks.queue_browser_task(goal, body.get("context", ""))
                return self._send_json({"ok": True, "id": task_id})
            if path.startswith("/api/tasks/") and path.endswith("/handoff"):
                tid = unquote(path.split("/")[3])
                return self._send_json({"ok": browser_tasks.handoff_takeover(tid), "id": tid})
            if path.startswith("/api/tasks/") and path.endswith("/handback"):
                tid = unquote(path.split("/")[3])
                return self._send_json({"ok": browser_tasks.handoff_return(tid, body.get("notes", "")), "id": tid})

            # Muse Spaces
            if path == "/api/spaces/build":
                prompt = body.get("prompt", "").strip()
                if not prompt:
                    return self._send_json({"error": "prompt required"}, 400)
                sp = spaces.generate_space_from_prompt(prompt)
                return self._send_json({"ok": True, "space": sp}, 201)
            if path.startswith("/api/spaces/"):
                parts = [unquote(p) for p in path[len("/api/spaces/"):].strip("/").split("/")]
                slug = parts[0]
                op = parts[1] if len(parts) > 1 else ""
                if op == "item":
                    text = body.get("text", "").strip()
                    if not text:
                        return self._send_json({"error": "text required"}, 400)
                    sp = spaces.add_item(slug, text, body.get("meta", ""), body.get("amount"))
                    return self._send_json({"ok": bool(sp), "space": sp})
                if op == "toggle":
                    sp = spaces.toggle_item(slug, body.get("item_id", ""))
                    return self._send_json({"ok": bool(sp), "space": sp})
                if op == "remove_item":
                    sp = spaces.remove_item(slug, body.get("item_id", ""))
                    return self._send_json({"ok": bool(sp), "space": sp})
                if op == "pin":
                    sp = spaces.toggle_pin(slug, body.get("pinned"))
                    return self._send_json({"ok": bool(sp), "space": sp})
                if op == "delete":
                    return self._send_json({"ok": spaces.delete_space(slug)})

            # Muse Goals
            if path == "/api/goals":
                title = body.get("title", "").strip()
                if not title:
                    return self._send_json({"error": "title required"}, 400)
                g = goals.create_goal(title, body.get("cadence", "once"), body.get("category", "personal"), body.get("steps"))
                return self._send_json({"ok": True, "goal": g}, 201)
            if path.startswith("/api/goals/"):
                parts = [unquote(p) for p in path[len("/api/goals/"):].strip("/").split("/")]
                gid = parts[0]
                op = parts[1] if len(parts) > 1 else ""
                if op == "step":
                    g = goals.toggle_step(gid, body.get("step_id", ""))
                    return self._send_json({"ok": bool(g), "goal": g})
                if op == "status":
                    g = goals.update_goal_status(gid, body.get("status", "active"))
                    return self._send_json({"ok": bool(g), "goal": g})
                if op == "delete":
                    return self._send_json({"ok": goals.delete_goal(gid)})

            # Profile & Widget Layout
            if path == "/api/profile":
                return self._send_json({"ok": True, "profile": profile.save_profile(body)})
            if path == "/api/widgets":
                return self._send_json({"ok": True, "profile": profile.update_widgets(body.get("widgets", []))})

            # Hayula Network & Tickets
            if path == "/api/network/peer":
                name = body.get("name", "").strip()
                url = body.get("url", "").strip()
                if not name or not url:
                    return self._send_json({"error": "name and url required"}, 400)
                peer = network.add_peer(name, url, body.get("role", ""), body.get("token", ""))
                return self._send_json({"ok": True, "peer": peer}, 201)
            if path == "/api/network/peer/delete":
                return self._send_json({"ok": network.remove_peer(body.get("id", ""))})
            if path == "/api/tickets":
                title = body.get("title", "").strip()
                if not title:
                    return self._send_json({"error": "title required"}, 400)
                res = network.create_ticket(title, body.get("desc", ""), body.get("severity", "info"), body.get("dept", "dev"))
                return self._send_json({"ok": True, **res}, 201)
            if path.startswith("/api/tickets/") and path.endswith("/status"):
                tid = unquote(path.split("/")[3])
                return self._send_json(network.update_ticket_status(tid, body.get("status", "open")))

            # Connectors & Permissions
            if path == "/api/connector":
                name = body.get("name", "").strip()
                token = body.get("token", "").strip()
                if not name or not token:
                    return self._send_json({"error": "name and token required"}, 400)
                connectors._save_token(name, token, body.get("mode", "ask"))
                core.record_activity("connector_linked", f"Linked connector: {name}", f"Mode: {body.get('mode', 'ask')}", actor="user", status="ok")
                return self._send_json({"ok": True, "name": name})
            if path == "/api/connector/permission":
                res = connectors.set_connector_permission(body.get("name", ""), body.get("mode"), body.get("enabled"))
                return self._send_json({"ok": True, **res})
            if path == "/api/connector/revoke":
                name = body.get("name", "")
                ok = connectors.revoke_connector(name)
                if ok:
                    core.record_activity("connector_revoked", f"Revoked connector: {name}", "", actor="user", status="warn")
                return self._send_json({"ok": ok, "name": name})

            # Standing rules & notifications
            if path == "/api/rule":
                state = core.load_state()
                rules = [r for r in state.get("standing_rules", []) if r.get("kind") != body.get("kind")]
                rules.append({"kind": body.get("kind"), "allow": body.get("decision") == "allow"})
                state["standing_rules"] = rules
                core.save_state(state)
                return self._send_json({"ok": True})
            if path == "/api/notify":
                ok = osbridge.send_notification(body.get("title", "Hayula Nabdh"), body.get("message", ""))
                return self._send_json({"ok": ok})

            # Security unban (fixed: now properly in do_POST)
            if path == "/api/security/unban":
                ip_to_unban = body.get("ip", "")
                if ip_to_unban:
                    security.unban(ip_to_unban)
                    return self._send_json({"ok": True, "unbanned": ip_to_unban})
                return self._send_json({"error": "no ip provided"}, 400)

            # Chat (OpenAI-compatible + Muse intents)
            if path in ("/api/chat", "/v1/chat/completions"):
                return self._send_json(api_chat(body))
            if path == "/v1/models":
                return self._send_json(api_models())

            # Auth management
            if path == "/api/auth/key":
                key = auth.generate_key(body.get("name", "mobile"))
                return self._send_json({"key": key, "note": "Store this securely. Shown once."})
            if path == "/api/auth/list":
                return self._send_json({"keys": auth.list_keys(), "enabled": auth.auth_enabled()})
            if path == "/api/auth/revoke":
                return self._send_json({"ok": auth.revoke_key(body.get("key", ""))})

            # DDNS, Tunnel, Remote
            if path == "/api/ddns/setup":
                provider = body.get("provider", "cloudflare")
                hostname = body.get("hostname", "")
                if provider == "cloudflare":
                    config = ddns.setup_cloudflare(hostname, body.get("cloudflare_token", ""))
                else:
                    config = ddns.setup_generic(hostname, body.get("update_url", ""))
                return self._send_json({"ok": True, "config": {k: v for k, v in config.items() if "token" not in k}})
            if path == "/api/ddns/update":
                return self._send_json(ddns.update_once())
            if path == "/api/tunnel/quick":
                return self._send_json(tunnel.start_quick_tunnel(body.get("port", DEFAULT_PORT)))
            if path == "/api/tunnel/status":
                return self._send_json(tunnel.get_tunnel_status())
            if path == "/api/remote/config":
                result = remote.save_configs(body.get("base_url", ""), body.get("api_key", ""))
                return self._send_json({"ok": True, "dir": result["dir"], "client": result["client"]})
        except Exception as e:
            return self._send_json({"error": str(e)}, 500)

        self._send_json({"error": "not found"}, 404)

    def do_DELETE(self):
        parsed = urlparse(self.path)
        path = parsed.path
        qs = parse_qs(parsed.query)
        if not self._check_security(path, qs, "DELETE"):
            return
        if path.startswith("/api/spaces/"):
            slug = unquote(path[len("/api/spaces/"):].strip("/"))
            return self._send_json({"ok": spaces.delete_space(slug)})
        if path.startswith("/api/goals/"):
            gid = unquote(path[len("/api/goals/"):].strip("/"))
            return self._send_json({"ok": goals.delete_goal(gid)})
        self._send_json({"error": "not found"}, 404)


def _try_muse_intent(user_msg: str, lang: str) -> dict | None:
    """Handle direct Muse-style creation commands right inside chat (works offline too)."""
    low = user_msg.lower().strip()
    if any(low.startswith(p) for p in ("build space", "create space", "new space", "make a tracker", "build a ", "اصنع مساحة", "انشئ مساحة", "أنشئ مساحة")):
        sp = spaces.generate_space_from_prompt(user_msg)
        reply = (
            f"✨ تم بناء مساحتك الجديدة **{sp['title']}** وتثبيتها في لوحة الجوال!\nيمكنك فتحها الآن من شريط المساحات وتعديل عناصرها."
            if lang == "ar"
            else f"✨ Built your new Space **{sp['title']}** and pinned it to your Home Widgets! Open it anytime from Spaces."
        )
        return {"content": reply, "created_space": sp}

    if any(low.startswith(p) for p in ("goal:", "new goal", "add goal", "هدف:", "هدف جديد")):
        clean = user_msg.split(":", 1)[-1].strip() if ":" in user_msg else user_msg
        g = goals.create_goal(clean)
        reply = (
            f"🎯 تم إنشاء الهدف **{g['title']}** بخطة من {len(g['steps'])} خطوات! سأتابعه معك وأستأذنك قبل أي خطوة خارجية."
            if lang == "ar"
            else f"🎯 Created goal **{g['title']}** with a {len(g['steps'])}-step plan! I'll track it and ask before external actions."
        )
        return {"content": reply, "created_goal": g}

    if any(low.startswith(p) for p in ("ticket:", "تذكرة:")):
        clean = user_msg.split(":", 1)[-1].strip()
        res = network.create_ticket(clean, "Created via Hayula Nabdh chat", "info", "dev")
        t = res["ticket"]
        reply = (
            f"📋 تم فتح التذكرة **{t['id']}** — {t['title']}"
            if lang == "ar"
            else f"📋 Created Hayula Ticket **{t['id']}** — {t['title']}"
        )
        return {"content": reply, "created_ticket": t}
    return None


def api_chat(body: dict) -> dict:
    """OpenAI-compatible chat endpoint with Nabdh persona + Muse Space/Goal intents."""
    prof = profile.load_profile()
    lang = body.get("lang") or prof.get("language", "en")

    if "messages" in body:
        messages = body["messages"]
        user_msg = next((m.get("content", "") for m in reversed(messages) if m.get("role") == "user"), "")
        system_msg = next((m.get("content", "") for m in messages if m.get("role") == "system"), "")
    else:
        user_msg = body.get("message", "")
        system_msg = body.get("system", "")

    if not user_msg:
        return {"error": "message required"}

    # Safety scan on outbound chat prompt
    safety_hits = safety.scan_text(user_msg)
    safety_note = f"⚠️ Masked {len(safety_hits)} sensitive item(s) locally." if safety_hits else ""

    # Check direct Muse creation intents first (works instantaneously even without Ollama)
    intent_res = _try_muse_intent(user_msg, lang)
    if intent_res:
        return _format_chat_response(intent_res["content"], "hayula-nabdh-local", extra=intent_res, safety_note=safety_note)

    model = body.get("model") or prof.get("default_model", "qwen4:35b-a3b")
    think = body.get("think", False)
    agent_name = prof.get("agent_name_ar") if lang == "ar" else prof.get("agent_name", "Nabdh")
    base_sys = system_msg or (
        f"You are {agent_name} (Hayula Nabdh / هيولى نبض), a local-first personal AI agent. "
        f"Tone: {prof.get('tone', '')}. Be concise, warm, and proactive."
    )
    prompt = f"{base_sys}\n\nUser: {user_msg}"

    ollama_url = os.environ.get("NABDH_OLLAMA_URL", "http://127.0.0.1:11434")
    payload = json.dumps({
        "model": model,
        "prompt": prompt,
        "think": think,
        "stream": False,
        "options": {"temperature": body.get("temperature", 0.7), "num_predict": body.get("max_tokens", 1024)},
    }).encode()

    req = urllib.request.Request(
        f"{ollama_url}/api/generate",
        data=payload,
        headers={"Content-Type": "application/json"},
    )
    try:
        with urllib.request.urlopen(req, timeout=8) as resp:
            result = json.loads(resp.read())
            content = result.get("response", "").strip()
            return _format_chat_response(content, model, usage={
                "prompt_tokens": result.get("prompt_eval_count", 0),
                "completion_tokens": result.get("eval_count", 0),
                "total_tokens": result.get("prompt_eval_count", 0) + result.get("eval_count", 0),
            }, safety_note=safety_note)
    except Exception:
        # Helpful local companion fallback when Ollama/Local AI Studio is not booted yet
        pending_n = len(core.pending_actions())
        goals_n = len(goals.list_goals("active"))
        spaces_n = len(spaces.list_spaces())
        if lang == "ar":
            fallback = (
                f"🐉 أهلاً! أنا **{agent_name}** (وضع الاستعداد المحلي — Ollama غير متصل حالياً).\n"
                f"• لديك الآن **{pending_n}** موافقات معلقة، **{goals_n}** أهداف نشطة، و **{spaces_n}** مساحات.\n"
                f"• جرّب كتابة: `اصنع مساحة متابعة القراءة` أو `هدف: تجهيز خطة الأسبوع` أو `تذكرة: مراجعة الخادم` — وسأنفذها فوراً!"
            )
        else:
            fallback = (
                f"🐉 Hi! I'm **{agent_name}** (local standby — Ollama/Local AI Studio isn't running on :11434 yet).\n"
                f"• You currently have **{pending_n}** pending approvals, **{goals_n}** active goals, and **{spaces_n}** Spaces.\n"
                f"• Try typing `build space: Weekly Workout Tracker`, `goal: Plan weekend trip`, or `ticket: Audit API` — I can execute those locally right now!"
            )
        return _format_chat_response(fallback, "nabdh-standby", safety_note=safety_note)


def _format_chat_response(content: str, model: str, usage: dict | None = None, extra: dict | None = None, safety_note: str = "") -> dict:
    resp = {
        "id": f"chatcmpl-{int(time.time())}",
        "object": "chat.completion",
        "created": int(time.time()),
        "model": model,
        "choices": [{
            "index": 0,
            "message": {"role": "assistant", "content": content},
            "finish_reason": "stop",
        }],
        "usage": usage or {"prompt_tokens": 0, "completion_tokens": 0, "total_tokens": 0},
    }
    if safety_note:
        resp["safety_note"] = safety_note
    if extra:
        for k in ("created_space", "created_goal", "created_ticket"):
            if k in extra:
                resp[k] = extra[k]
    return resp


def api_models() -> dict:
    models = []
    try:
        ollama_url = os.environ.get("NABDH_OLLAMA_URL", "http://127.0.0.1:11434")
        with urllib.request.urlopen(f"{ollama_url}/api/tags", timeout=1.5) as resp:
            models = [m["name"] for m in json.loads(resp.read()).get("models", [])]
    except Exception:
        pass
    return {
        "object": "list",
        "data": [{"id": m, "object": "model", "created": int(time.time()), "owned_by": "hayula-nabdh"} for m in models],
    }


def api_status() -> dict:
    status = {"version": __version__, "app": "Hayula Nabdh"}
    models = api_models()["data"]
    status["ollama"] = {"ok": len(models) > 0, "models": [m["id"] for m in models[:10]], "count": len(models)}
    status["permissions"] = screen.check_permission_status()
    status["pending_actions"] = len(core.pending_actions())
    status["browser_tasks"] = len([t for t in browser_tasks.list_tasks() if t.get("status") in ("queued", "in_progress", "user_control")])
    status["connectors"] = len(connectors.list_connectors())
    status["spaces_count"] = len(spaces.list_spaces())
    status["goals_active"] = len(goals.list_goals("active"))

    state = core.load_state()
    status["last_brief"] = state.get("last_brief")
    status["last_brief_text"] = state.get("last_brief_text", "")
    status["midday_last_check"] = state.get("midday_last_check")

    try:
        r = subprocess.run(["df", "-h", "/"], capture_output=True, text=True, timeout=3)
        lines = r.stdout.strip().split("\n")
        if len(lines) > 1 and len(lines[1].split()) > 3:
            status["disk_free"] = lines[1].split()[3]
    except Exception:
        pass

    status["platform"] = osbridge.platform_info()
    return status


def api_bootstrap() -> dict:
    """Single aggregated payload for fast mobile PWA & Flutter startup."""
    return {
        "status": api_status(),
        "profile": profile.load_profile(),
        "pending": core.pending_actions(),
        "goals": goals.list_goals(),
        "spaces": spaces.list_spaces(),
        "tasks": browser_tasks.list_tasks(),
        "activity": core.list_activity(25),
        "network": {"stack": network.probe_stack(), "peers": network.list_peers()},
        "tickets": network.list_tickets(),
        "connectors": connectors.list_connectors_detailed(),
    }


def api_act(body: dict) -> dict:
    action = {
        "kind": body.get("kind", ""),
        "description": body.get("description", ""),
        "target": body.get("target", ""),
    }
    if not action["kind"]:
        return {"error": "kind required"}

    safety_result = safety.check_action_content(action)
    if safety_result["blocked"]:
        core.record_activity("safety_blocked", f"Blocked sensitive action: {action['kind']}", safety_result["message"], status="danger")
        return {"blocked": True, "message": safety_result["message"], "findings": safety_result["findings"]}

    classification = auto_approve.classify_action(action)
    action_id = core.queue_action(action)

    result = {"id": action_id, "classification": classification}
    if classification["decision"] == "AUTO":
        core.resolve_action(action_id, True)
        result["approved"] = True
        result["execution"] = executor.execute_action(action)
    else:
        result["approved"] = False
    return result


def resolve_bind_host(host: str = "127.0.0.1", lan: bool = False, allow_wildcard: bool = False) -> str:
    """Resolve and validate the bind address.

    Refuses wildcard binds (`0.0.0.0`, `::`) unless `allow_wildcard=True`.
    When `lan=True`, resolves the single primary private LAN IPv4 interface.
    """
    if lan:
        lan_ip = detect_lan_ip()
        if not lan_ip:
            raise ValueError(
                "Could not detect a private LAN IPv4 address. Pass --host <LAN-IP> explicitly "
                "or use 127.0.0.1 with Tailscale / Cloudflare Tunnel."
            )
        return lan_ip
    clean = (host or "127.0.0.1").strip()
    if clean in WILDCARD_HOSTS and not allow_wildcard:
        raise ValueError(
            "Refusing wildcard bind (0.0.0.0 / ::) by default because it exposes Nabdh on every interface. "
            "Use 127.0.0.1 + Tailscale/Cloudflare Tunnel, --lan (single private LAN IP), "
            "or pass --allow-wildcard explicitly if behind a trusted firewall."
        )
    return clean


def start_server(
    port: int = DEFAULT_PORT,
    background: bool = False,
    host: str = "127.0.0.1",
    lan: bool = False,
    allow_wildcard: bool = False,
):
    """Start the Hayula Nabdh threaded HTTP server with strict bind & auth safety."""
    bind_host = resolve_bind_host(host=host, lan=lan, allow_wildcard=allow_wildcard)
    non_loopback = not is_loopback_host(bind_host)

    if non_loopback and not auth._load_keys():
        auth.generate_key("lan-auto")
        print("🔐 Auto-generated an API key for non-loopback access (saved chmod 600 in ~/.nabdh/api_keys.json).")

    ThreadingHTTPServer.allow_reuse_address = True
    server = ThreadingHTTPServer((bind_host, port), NabdhHandler)
    server.require_auth = non_loopback
    mode_note = " (auth enforced)" if (non_loopback or auth.auth_enabled()) else " (localhost only)"
    print(f"🐉 Hayula Nabdh (هيولى نبض) GUI & API: http://{bind_host}:{port}{mode_note}")
    if background:
        t = threading.Thread(target=server.serve_forever, daemon=True)
        t.start()
        return server
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nShutting down Hayula Nabdh.")
        server.shutdown()


def main():
    import argparse
    p = argparse.ArgumentParser(description="Hayula Nabdh HTTP Server")
    p.add_argument("--port", type=int, default=DEFAULT_PORT)
    p.add_argument("--host", default="127.0.0.1", help="Bind address (default: 127.0.0.1)")
    p.add_argument("--lan", action="store_true", help="Bind to the single detected private LAN IP with mandatory API key auth")
    p.add_argument("--allow-wildcard", action="store_true", help="Explicitly allow binding 0.0.0.0 / :: (auth enforced)")
    args = p.parse_args()
    start_server(args.port, host=args.host, lan=args.lan, allow_wildcard=args.allow_wildcard)


if __name__ == "__main__":
    main()
