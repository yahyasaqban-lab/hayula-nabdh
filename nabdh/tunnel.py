#!/usr/bin/env python3
"""Cloudflare Tunnel setup — stable hostname without port forwarding.

Creates a cloudflared tunnel pointing at the local Nabdh server.
Provides a stable HTTPS URL like: https://nabdh.yourname.com

Requires: cloudflared binary + Cloudflare account with a domain.
"""
import json
import subprocess
import shutil
import urllib.request
from pathlib import Path

from nabdh.paths import get_home
NABDH_HOME = get_home()
TUNNEL_CONFIG = NABDH_HOME / "tunnel.json"


def check_cloudflared() -> bool:
    """Check if cloudflared is installed."""
    return shutil.which("cloudflared") is not None


def install_cloudflared() -> bool:
    """Install cloudflared via Homebrew (macOS) or direct download."""
    import platform
    system = platform.system()

    if system == "Darwin":
        if shutil.which("brew"):
            r = subprocess.run(["brew", "install", "cloudflared"], capture_output=True, text=True, timeout=300)
            return r.returncode == 0
    elif system == "Linux":
        # Try direct download
        import urllib.request
        url = "https://github.com/cloudflare/cloudflared/releases/latest/download/cloudflared-linux-amd64"
        dest = Path("/usr/local/bin/cloudflared")
        try:
            urllib.request.urlretrieve(url, dest)
            dest.chmod(0o755)
            return True
        except Exception:
            return False
    return False


def setup_tunnel(port: int = 8777, hostname: str = "", token: str = "") -> dict:
    """Set up a Cloudflare Tunnel.

    Two modes:
    1. Quick tunnel (no account needed): gives random *.trycloudflare.com URL
    2. Named tunnel (needs Cloudflare account): gives your custom hostname

    For named tunnels, you need a Cloudflare Zero Trust token.
    """
    config = {
        "port": port,
        "hostname": hostname,
        "mode": "named" if token else "quick",
    }

    if token:
        # Named tunnel — needs cloudflared installed + authenticated
        if not check_cloudflared():
            return {"error": "cloudflared not installed. Run: brew install cloudflared"}
        config["mode"] = "named"
        config["token"] = token
    else:
        config["mode"] = "quick"

    TUNNEL_CONFIG.parent.mkdir(parents=True, exist_ok=True)
    TUNNEL_CONFIG.write_text(json.dumps(config, indent=2))
    return config


def start_quick_tunnel(port: int = 8777) -> dict:
    """Start a quick tunnel (no account needed, random URL)."""
    if not check_cloudflared():
        if not install_cloudflared():
            return {"error": "Could not install cloudflared"}

    # Start quick tunnel
    proc = subprocess.Popen(
        ["cloudflared", "tunnel", "--url", f"http://127.0.0.1:{port}", "--no-autoupdate"],
        stdout=subprocess.PIPE, stderr=subprocess.PIPE,
    )

    # Parse the URL from stderr (cloudflared prints it there)
    import time
    time.sleep(3)
    # Read available output
    import select
    import os
    import fcntl

    # Set stderr to non-blocking
    fd = proc.stderr.fileno()
    fl = fcntl.fcntl(fd, fcntl.F_GETFL)
    fcntl.fcntl(fd, fcntl.F_SETFL, fl | os.O_NONBLOCK)

    url = ""
    try:
        output = proc.stderr.read(4096).decode()
        for line in output.split("\n"):
            if "trycloudflare.com" in line:
                # Extract URL
                import re
                match = re.search(r"https://[a-zA-Z0-9-]+\.trycloudflare\.com", line)
                if match:
                    url = match.group()
                    break
    except Exception:
        pass

    return {
        "url": url,
        "pid": proc.pid,
        "note": "Quick tunnel URL is random and changes on restart. Use named tunnel for stability." if url else "URL not yet available — check cloudflared output",
    }


def get_tunnel_status() -> dict:
    """Get current tunnel config + status."""
    if not TUNNEL_CONFIG.exists():
        return {"configured": False}
    config = json.loads(TUNNEL_CONFIG.read_text())
    config["cloudflared_installed"] = check_cloudflared()
    return {"configured": True, **config}