#!/usr/bin/env python3
"""API key authentication for the Hayula Nabdh server.

Keys are stored in ~/.nabdh/api_keys.json (chmod 600).
Auth via:
  - Header: X-API-Key: ***
  - Query param: ?api_key=***
  - Bearer token: Authorization: Bearer <key>

If no keys are configured, auth is DISABLED (local-only mode).
Set NABDH_NO_AUTH=1 to force-disable even when keys exist.
"""
import hmac
import json
import os
import secrets
from datetime import datetime, timezone
from pathlib import Path

from nabdh.paths import get_subpath


def _keys_file() -> Path:
    return get_subpath("api_keys.json")


def _load_keys() -> dict:
    kf = _keys_file()
    if kf.exists():
        try:
            return json.loads(kf.read_text(encoding="utf-8"))
        except Exception:
            return {}
    return {}


def _save_keys(keys: dict):
    kf = _keys_file()
    kf.write_text(json.dumps(keys, indent=2), encoding="utf-8")
    try:
        kf.chmod(0o600)
    except OSError:
        pass


def generate_key(name: str = "default") -> str:
    """Generate a new Nabdh API key."""
    keys = _load_keys()
    key = "nabdh_" + secrets.token_urlsafe(32)
    keys[key] = {
        "name": name,
        "created_at": datetime.now(timezone.utc).isoformat(),
        "last_used": None,
    }
    _save_keys(keys)
    return key


def revoke_key(key: str) -> bool:
    """Revoke an API key by exact key or prefix."""
    keys = _load_keys()
    target = None
    for k in keys:
        if k == key or (key and k.startswith(key.rstrip("."))):
            target = k
            break
    if target:
        del keys[target]
        _save_keys(keys)
        return True
    return False


def list_keys() -> list:
    """List configured keys (without exposing full key values)."""
    keys = _load_keys()
    return [
        {
            "prefix": k[:14] + "...",
            "name": v.get("name", "?"),
            "created_at": v.get("created_at", "?"),
            "last_used": v.get("last_used"),
        }
        for k, v in keys.items()
    ]


def auth_enabled() -> bool:
    """Check if auth is enabled (keys exist and not force-disabled)."""
    if os.environ.get("NABDH_NO_AUTH") == "1" or os.environ.get("DUET_NO_AUTH") == "1":
        return False
    return len(_load_keys()) > 0


def authenticate(provided_key: str, require_key: bool = False) -> bool:
    """Verify an API key using constant-time comparison.

    When `require_key=True` (used for any non-loopback / remote request),
    `NABDH_NO_AUTH` is ignored and a valid stored key is strictly required.
    """
    if not require_key and not auth_enabled():
        return True
    if not provided_key:
        return False

    keys = _load_keys()
    for stored_key in keys:
        if hmac.compare_digest(provided_key, stored_key):
            keys[stored_key]["last_used"] = datetime.now(timezone.utc).isoformat()
            _save_keys(keys)
            return True
    return False


def extract_key(headers, query_params: dict) -> str:
    """Extract API key from request headers or query params."""
    key = headers.get("X-API-Key", "")
    if key:
        return key
    auth = headers.get("Authorization", "")
    if auth.startswith("Bearer "):
        return auth[7:]
    val = query_params.get("api_key", "")
    if isinstance(val, list):
        return val[0] if val else ""
    return val