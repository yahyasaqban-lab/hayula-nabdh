#!/usr/bin/env python3
"""Hayula Nabdh (هيولى نبض) App — native window & mobile PWA launcher.

Launches the Nabdh HTTP server (Mobile PWA + REST API) in a background thread
and opens it in a native desktop window via pywebview (falling back to the
default browser if pywebview is absent).

Usage:
  python3 app.py                      # native desktop window
  python3 app.py --browser            # open in default browser
  python3 app.py --headless           # server-only (mobile LAN / Termux / tunnel)
  python3 app.py --host 0.0.0.0       # expose on LAN for your phone
  python3 app.py --port 8777          # custom port
"""
import argparse
import sys
import time
import webbrowser
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from nabdh.server import DEFAULT_PORT, start_server


def run_native(port: int, host: str = "127.0.0.1"):
    """Open Hayula Nabdh in a native desktop window."""
    try:
        import webview
    except ImportError:
        print("pywebview not installed — opening in browser instead.")
        print("Install with: pip install pywebview")
        return run_browser(port, host)

    start_server(port, background=True, host=host)
    url = f"http://{'127.0.0.1' if host == '0.0.0.0' else host}:{port}"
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


def run_browser(port: int, host: str = "127.0.0.1"):
    """Start the server and open in the default browser."""
    server = start_server(port, background=True, host=host)
    url = f"http://{'127.0.0.1' if host == '0.0.0.0' else host}:{port}"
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
    p.add_argument("--host", default="127.0.0.1", help="Bind address (use 0.0.0.0 for mobile LAN access)")
    args = p.parse_args()

    if args.headless:
        start_server(args.port, background=False, host=args.host)
    elif args.browser:
        run_browser(args.port, args.host)
    else:
        run_native(args.port, args.host)


if __name__ == "__main__":
    main()
