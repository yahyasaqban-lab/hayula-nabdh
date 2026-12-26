#!/usr/bin/env python3
"""Dynamic DNS updater — keeps a hostname pointing at this machine.

Supports:
  1. Cloudflare (recommended): free, API token, auto-updates A record
  2. Generic: any provider with a simple update URL (DuckDNS, No-IP, etc.)

Config: ~/.nabdh/ddns.json
  {
    "provider": "cloudflare",
    "hostname": "nabdh.hayula.xyz",
    "cloudflare_token": "***",
    "cloudflare_zone_id": "abc123",
    "record_id": "def456",       // optional, auto-detected
    "update_url": null,           // for generic providers
    "check_interval": 300         // seconds between IP checks
  }
"""
import json
import subprocess
import time
import urllib.request
import urllib.parse
from pathlib import Path

from nabdh.paths import get_home
NABDH_HOME = get_home()
DDNS_CONFIG = NABDH_HOME / "ddns.json"
IP_CACHE = NABDH_HOME / ".current_ip"


def load_config() -> dict:
    if DDNS_CONFIG.exists():
        return json.loads(DDNS_CONFIG.read_text())
    return {}


def save_config(config: dict):
    NABDH_HOME.mkdir(parents=True, exist_ok=True)
    DDNS_CONFIG.write_text(json.dumps(config, indent=2))
    DDNS_CONFIG.chmod(0o600)


def get_current_ip() -> str:
    """Get the current public IP (or LAN IP if no public check available)."""
    # Try public IP services
    for url in ["https://api.ipify.org", "https://ifconfig.me/ip", "https://icanhazip.com"]:
        try:
            with urllib.request.urlopen(url, timeout=5) as resp:
                ip = resp.read().decode().strip()
                if ip:
                    return ip
        except Exception:
            continue

    # Fallback: LAN IP
    try:
        import socket
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        ip = s.getsockname()[0]
        s.close()
        return ip
    except Exception:
        return "127.0.0.1"


def resolve_hostname(hostname: str) -> str:
    """Resolve a hostname to its current IP."""
    try:
        import socket
        return socket.gethostbyname(hostname)
    except Exception:
        return ""


# ── Cloudflare ─────────────────────────────────────────────

def cf_api_request(token: str, method: str, path: str, data: dict = None) -> dict:
    """Make a Cloudflare API request."""
    url = f"https://api.cloudflare.com/client/v4{path}"
    body = json.dumps(data).encode() if data else None
    req = urllib.request.Request(url, data=body, method=method)
    req.add_header("Authorization", f"Bearer {token}")
    req.add_header("Content-Type", "application/json")
    try:
        with urllib.request.urlopen(req, timeout=15) as resp:
            return json.loads(resp.read())
    except urllib.error.HTTPError as e:
        return {"success": False, "errors": [str(e)]}


def cf_find_zone_id(token: str, zone_name: str) -> str:
    """Find Cloudflare zone ID for a domain."""
    result = cf_api_request(token, "GET", f"/zones?name={zone_name}")
    if result.get("success") and result.get("result"):
        return result["result"][0]["id"]
    return ""


def cf_find_record_id(token: str, zone_id: str, record_name: str) -> str:
    """Find DNS record ID for a hostname."""
    result = cf_api_request(token, "GET", f"/zones/{zone_id}/dns_records?name={record_name}&type=A")
    if result.get("success") and result.get("result"):
        return result["result"][0]["id"]
    return ""


def cf_update_record(token: str, zone_id: str, record_id: str, ip: str) -> bool:
    """Update a Cloudflare DNS A record."""
    result = cf_api_request(token, "PUT", f"/zones/{zone_id}/dns_records/{record_id}", {
        "type": "A",
        "name": load_config().get("hostname", ""),
        "content": ip,
        "ttl": 120,  # 2 minutes
    })
    return result.get("success", False)


def cf_create_record(token: str, zone_id: str, hostname: str, ip: str) -> bool:
    """Create a new Cloudflare DNS A record."""
    result = cf_api_request(token, "POST", f"/zones/{zone_id}/dns_records", {
        "type": "A",
        "name": hostname,
        "content": ip,
        "ttl": 120,
    })
    return result.get("success", False)


# ── Generic provider ───────────────────────────────────────

def generic_update(config: dict, ip: str) -> bool:
    """Update via a generic update URL (DuckDNS, No-IP, etc.)."""
    update_url = config.get("update_url", "")
    if not update_url:
        return False
    # Replace {ip} placeholder if present
    url = update_url.replace("{ip}", ip)
    try:
        with urllib.request.urlopen(url, timeout=10) as resp:
            return resp.status == 200
    except Exception:
        return False


# ── Main updater ───────────────────────────────────────────

def update_once() -> dict:
    """Check IP and update DNS if changed. Returns status dict."""
    config = load_config()
    if not config:
        return {"status": "no_config", "message": "No DDNS config. Run: nabdh ddns setup"}

    current_ip = get_current_ip()
    hostname = config.get("hostname", "")

    # Check if update needed
    cached_ip = ""
    if IP_CACHE.exists():
        cached_ip = IP_CACHE.read_text().strip()

    if current_ip == cached_ip and not config.get("force_update"):
        return {"status": "unchanged", "ip": current_ip, "hostname": hostname}

    provider = config.get("provider", "cloudflare")
    success = False
    message = ""

    if provider == "cloudflare":
        token = config.get("cloudflare_token", "")
        zone_id = config.get("cloudflare_zone_id", "")

        if not token:
            return {"status": "error", "message": "No Cloudflare token"}

        # Auto-detect zone ID if not set
        if not zone_id:
            zone_name = hostname.split(".", 1)[-1] if "." in hostname else hostname
            zone_id = cf_find_zone_id(token, zone_name)
            if zone_id:
                config["cloudflare_zone_id"] = zone_id
                save_config(config)

        if not zone_id:
            return {"status": "error", "message": f"Could not find zone for {hostname}"}

        # Find or create record
        record_id = config.get("record_id", "")
        if not record_id:
            record_id = cf_find_record_id(token, zone_id, hostname)
            if record_id:
                config["record_id"] = record_id
                save_config(config)

        if record_id:
            success = cf_update_record(token, zone_id, record_id, current_ip)
            message = f"Updated {hostname} -> {current_ip}"
        else:
            success = cf_create_record(token, zone_id, hostname, current_ip)
            message = f"Created {hostname} -> {current_ip}"

    elif provider == "generic":
        success = generic_update(config, current_ip)
        message = f"Generic update for {hostname} -> {current_ip}"

    if success:
        IP_CACHE.write_text(current_ip)
        config["last_update"] = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
        config["last_ip"] = current_ip
        save_config(config)

    return {"status": "updated" if success else "failed", "ip": current_ip, "hostname": hostname, "message": message}


def run_daemon(interval: int = 300):
    """Run the DDNS updater as a daemon loop."""
    config = load_config()
    interval = config.get("check_interval", interval)
    print(f"🌐 DDNS daemon: checking every {interval}s")
    while True:
        result = update_once()
        print(f"  [{time.strftime('%H:%M:%S')}] {result['status']}: {result.get('message', result.get('ip', ''))}")
        time.sleep(interval)


# ── CLI helpers ────────────────────────────────────────────

def setup_cloudflare(hostname: str, token: str) -> dict:
    """Set up Cloudflare DDNS."""
    config = {
        "provider": "cloudflare",
        "hostname": hostname,
        "cloudflare_token": token,
        "check_interval": 300,
    }
    # Auto-detect zone
    zone_name = hostname.split(".", 1)[-1] if "." in hostname else hostname
    zone_id = cf_find_zone_id(token, zone_name)
    if zone_id:
        config["cloudflare_zone_id"] = zone_id
        # Auto-detect record
        record_id = cf_find_record_id(token, zone_id, hostname)
        if record_id:
            config["record_id"] = record_id

    save_config(config)
    return config


def setup_generic(hostname: str, update_url: str) -> dict:
    """Set up generic provider DDNS."""
    config = {
        "provider": "generic",
        "hostname": hostname,
        "update_url": update_url,
        "check_interval": 300,
    }
    save_config(config)
    return config