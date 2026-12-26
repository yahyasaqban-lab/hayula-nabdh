#!/usr/bin/env python3
"""Screen awareness module — captures screen and describes it via local VLM.

Requires: Screen Recording permission (one-time macOS TCC grant).
Uses: qwen4:35b-a3b which has vision capability via Ollama.

Fallback: if screen capture fails (no permission), uses window titles
via AppleScript (needs Accessibility permission) or returns status.
"""
import base64
from typing import Optional
import json
import subprocess
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

OLLAMA = "http://127.0.0.1:11434"
VISION_MODEL = "qwen4:35b-a3b"
SCREENSHOT_PATH = "/tmp/nabdh-screen.png"


def capture_screen() -> Optional[bytes]:
    """Capture the main display. Returns PNG bytes or None if no permission."""
    try:
        r = subprocess.run(
            ["screencapture", "-x", SCREENSHOT_PATH],
            capture_output=True, text=True, timeout=10,
        )
        if r.returncode == 0 and Path(SCREENSHOT_PATH).exists():
            return Path(SCREENSHOT_PATH).read_bytes()
    except Exception:
        pass
    return None


def get_window_info() -> list:
    """Get visible window titles via AppleScript (needs Accessibility)."""
    try:
        script = '''
        tell application "System Events"
            set windowList to {}
            repeat with proc in (processes whose background only is false and visible is true)
                try
                    repeat with w in (windows of proc)
                        set end of windowList to (name of proc) & "|" & (name of w)
                    end repeat
                end try
            end repeat
            return windowList
        end tell
        '''
        r = subprocess.run(
            ["osascript", "-e", script],
            capture_output=True, text=True, timeout=10,
        )
        if r.returncode == 0:
            return [w.split("|") for w in r.stdout.strip().split("\n") if "|" in w]
    except Exception:
        pass
    return []


def describe_screen(png_bytes: bytes, question: str = "Describe what is on screen. List visible applications, open documents, and any notable content.") -> str:
    """Send screenshot to local VLM and get description."""
    b64 = base64.b64encode(png_bytes).decode()
    payload = json.dumps({
        "model": VISION_MODEL,
        "prompt": question,
        "images": [b64],
        "think": False,
        "stream": False,
        "options": {"temperature": 0.2, "num_predict": 512},
    }).encode()
    req = urllib.request.Request(
        f"{OLLAMA}/api/generate",
        data=payload,
        headers={"Content-Type": "application/json"},
    )
    try:
        with urllib.request.urlopen(req, timeout=120) as resp:
            return json.loads(resp.read()).get("response", "")
    except Exception as e:
        return f"[vision failed: {e}]"


def get_screen_state(question: str = None) -> dict:
    """Full screen awareness: capture + describe.

    Returns:
        {"mode": "vision"|"windows"|"unavailable", "description": str, "windows": list}
    """
    if question is None:
        question = "Describe what is on screen concisely. List: 1) Visible applications 2) Open documents/files 3) Any urgent notifications or alerts 4) What the user appears to be working on."

    # Try full vision capture
    png = capture_screen()
    if png:
        desc = describe_screen(png, question)
        return {"mode": "vision", "description": desc, "windows": get_window_info()}

    # Fallback: window titles only
    windows = get_window_info()
    if windows:
        window_desc = "\n".join(f"- {app}: {title}" for app, title in windows[:20])
        return {
            "mode": "windows",
            "description": f"Screen capture unavailable (no Screen Recording permission). Visible windows:\n{window_desc}",
            "windows": windows,
        }

    return {
        "mode": "unavailable",
        "description": "No screen access. Grant permissions:\n"
                       "1. System Settings > Privacy & Security > Screen Recording > (your terminal)\n"
                       "2. System Settings > Privacy & Security > Accessibility > (your terminal)",
        "windows": [],
    }


def check_permission_status() -> dict:
    """Check which permissions are granted."""
    status = {"screen_recording": False, "accessibility": False}

    # Screen Recording: try a capture
    png = capture_screen()
    status["screen_recording"] = png is not None

    # Accessibility: try a simple AppleScript
    try:
        r = subprocess.run(
            ["osascript", "-e", 'tell application "System Events" to return name'],
            capture_output=True, text=True, timeout=5,
        )
        status["accessibility"] = r.returncode == 0
    except Exception:
        pass

    return status