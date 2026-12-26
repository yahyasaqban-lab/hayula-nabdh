#!/usr/bin/env python3
"""Security hardening for the Hayula Nabdh server.

1. Rate limiting per IP (token bucket)
2. Auto IP ban after repeated auth failures
3. Structured audit log of API access
"""
import json
import threading
import time
from collections import defaultdict
from pathlib import Path

from nabdh.paths import get_subpath


def _audit_log() -> Path:
    return get_subpath("audit.log")


def _rate_config() -> Path:
    return get_subpath("rate_limit.json")


def _ban_config() -> Path:
    return get_subpath("ip_bans.json")


DEFAULT_LIMITS = {
    "default": 120,
    "window_seconds": 60,
    "chat_per_minute": 20,
}

_buckets = defaultdict(list)
_lock = threading.Lock()

DEFAULT_BAN = {
    "max_failures": 5,
    "failure_window": 300,
    "ban_seconds": 3600,
}
WHITELIST_IPS = {"127.0.0.1", "::1", "localhost"}

_fail_counts = defaultdict(list)
_bans = {}


def load_limits() -> dict:
    rc = _rate_config()
    if rc.exists():
        try:
            return {**DEFAULT_LIMITS, **json.loads(rc.read_text(encoding="utf-8"))}
        except Exception:
            pass
    return DEFAULT_LIMITS


def check_rate_limit(ip: str, is_chat: bool = False) -> tuple:
    """Returns (allowed: bool, retry_after: int)."""
    limits = load_limits()
    now = time.time()
    window = limits["window_seconds"]
    limit = limits["chat_per_minute"] if is_chat else limits["default"]
    key = f"{ip}:chat" if is_chat else ip

    with _lock:
        _buckets[key] = [t for t in _buckets[key] if now - t < window]
        if len(_buckets[key]) >= limit:
            retry_after = int(window - (now - _buckets[key][0])) + 1
            return False, retry_after
        _buckets[key].append(now)
        return True, 0


def load_ban_config() -> dict:
    bc = _ban_config()
    if bc.exists():
        try:
            return {**DEFAULT_BAN, **json.loads(bc.read_text(encoding="utf-8"))}
        except Exception:
            pass
    return DEFAULT_BAN


def is_banned(ip: str) -> bool:
    if ip in WHITELIST_IPS:
        return False
    with _lock:
        expiry = _bans.get(ip)
        if expiry is None:
            return False
        if time.time() > expiry:
            del _bans[ip]
            return False
        return True


def record_auth_failure(ip: str):
    if ip in WHITELIST_IPS:
        return
    cfg = load_ban_config()
    now = time.time()
    with _lock:
        _fail_counts[ip] = [t for t in _fail_counts[ip] if now - t < cfg["failure_window"]]
        _fail_counts[ip].append(now)
        if len(_fail_counts[ip]) >= cfg["max_failures"]:
            _bans[ip] = now + cfg["ban_seconds"]
            _fail_counts[ip] = []
            audit(ip, "SYSTEM", "IP_BAN", 403, f"banned for {cfg['ban_seconds']}s after {cfg['max_failures']} failed auths")


def unban(ip: str):
    with _lock:
        _bans.pop(ip, None)
        _fail_counts.pop(ip, None)


def audit(client_ip: str, method: str, path: str, status: int, key_name: str = ""):
    entry = {
        "ts": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "ip": client_ip,
        "method": method,
        "path": path,
        "status": status,
        "key": key_name,
    }
    try:
        with _audit_log().open("a", encoding="utf-8") as f:
            f.write(json.dumps(entry) + "\n")
    except Exception:
        pass


def recent_audit(n: int = 50) -> list:
    al = _audit_log()
    if not al.exists():
        return []
    lines = al.read_text(encoding="utf-8").strip().split("\n")[-n:]
    out = []
    for line in lines:
        try:
            out.append(json.loads(line))
        except Exception:
            pass
    return list(reversed(out))