#!/usr/bin/env python3
"""Hayula Nabdh (هيولى نبض) App — native window & mobile PWA launcher.

Launches the Nabdh HTTP server (Mobile PWA + REST API) in a background thread
and opens it in a native desktop window via pywebview (falling back to the
default browser if pywebview is absent).

Usage:
  python3 app.py                      # native desktop window (127.0.0.1 only)
  python3 app.py --browser            # open in default browser
  python3 app.py --headless           # server-only (127.0.0.1 + Tailscale / Cloudflare Tunnel)
  python3 app.py --headless --lan     # bind single private LAN IP with mandatory API key auth
  python3 app.py --port 8777          # custom port
"""
import argparse
import sys
import time
import webbrowser
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from nabdh.server import DEFAULT_PORT, resolve_bind_host, start_server


def run_native(port: int, host: str = "127.0.0.1", lan: bool = False, allow_wildcard: bool = False):
    """Open Hayula Nabdh in a native desktop window."""
    try:
        import webview
    except ImportError:
        print("pywebview not installed — opening in browser instead.")
        print("Install with: pip install pywebview")
        return run_browser(port, host, lan=lan, allow_wildcard=allow_wildcard)

    bind_host = resolve_bind_host(host=host, lan=lan, allow_wildcard=allow_wildcard)
    start_server(port, background=True, host=bind_host, allow_wildcard=allow_wildcard)
    url = f"http://{'127.0.0.1' if bind_host in ('0.0.0.0', '::') else bind_host}:{port}"
    time.sleep(0.4)

    webview.create_window(
        "Hayula Nabdh · هيولى نبض",
        url,
        width=1180,
        height=780,
        min_size=(390, 660),
        background_color="#0a0a0f",
    )
    webview.start()


def run_browser(port: int, host: str = "127.0.0.1", lan: bool = False, allow_wildcard: bool = False):
    """Start the server and open in the default browser."""
    bind_host = resolve_bind_host(host=host, lan=lan, allow_wildcard=allow_wildcard)
    server = start_server(port, background=True, host=bind_host, allow_wildcard=allow_wildcard)
    url = f"http://{'127.0.0.1' if bind_host in ('0.0.0.0', '::') else bind_host}:{port}"
    time.sleep(0.3)
    webbrowser.open(url)
    print(f"🐉 Hayula Nabdh running at {url} — press Ctrl+C to stop.")
    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        print("\nShutting down.")
        server.shutdown()


def main():
    p = argparse.ArgumentParser(description="Hayula Nabdh (هيولى نبض) — Personal Local AI Agent")
    p.add_argument("--browser", action="store_true", help="Open in browser instead of native window")
    p.add_argument("--headless", action="store_true", help="Run server only without opening a window")
    p.add_argument("--port", type=int, default=DEFAULT_PORT, help=f"Server port (default: {DEFAULT_PORT})")
    p.add_argument("--host", default="127.0.0.1", help="Bind address (default: 127.0.0.1)")
    p.add_argument("--lan", action="store_true", help="Bind to single private LAN IP with mandatory API key auth")
    p.add_argument("--allow-wildcard", action="store_true", help="Explicitly allow 0.0.0.0 / :: wildcard bind (auth enforced)")
    args = p.parse_args()

    if args.headless:
        start_server(args.port, background=False, host=args.host, lan=args.lan, allow_wildcard=args.allow_wildcard)
    elif args.browser:
        run_browser(args.port, args.host, lan=args.lan, allow_wildcard=args.allow_wildcard)
    else:
        run_native(args.port, args.host, lan=args.lan, allow_wildcard=args.allow_wildcard)


if __name__ == "__main__":
    main()
