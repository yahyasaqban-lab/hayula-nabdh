#!/usr/bin/env python3
"""Action executor — runs approved actions via AppleScript/shell.

Every action goes through the approval gate first.
This module only executes AFTER approval.
"""
import json
import subprocess
import shlex
from pathlib import Path


def execute_action(action: dict) -> dict:
    """Execute an approved action. Returns {"success": bool, "output": str}."""
    kind = action.get("kind", "")
    executor = EXECUTORS.get(kind)
    if not executor:
        return {"success": False, "output": f"No executor for kind: {kind}"}
    try:
        result = executor(action)
        return {"success": True, "output": str(result)[:2000]}
    except Exception as e:
        return {"success": False, "output": str(e)[:500]}


# ── Executors ──────────────────────────────────────────────

def _run_shell(cmd: str, timeout: int = 60) -> str:
    """Run a shell command safely."""
    r = subprocess.run(
        cmd, shell=True, capture_output=True, text=True, timeout=timeout,
    )
    output = r.stdout + r.stderr
    return output[:2000] if output else f"exit code: {r.returncode}"


def exec_applescript(action: dict) -> str:
    """Run an AppleScript command."""
    script = action.get("description", "")
    if not script:
        raise ValueError("No AppleScript in description")
    return _run_shell(f"osascript -e {shlex.quote(script)}", timeout=30)


def exec_shell(action: dict) -> str:
    """Run a shell command (from target field)."""
    cmd = action.get("target", "")
    if not cmd:
        raise ValueError("No command in target")
    # Safety: block dangerous patterns
    blocked = ["rm -rf /", "mkfs", "dd if=", ":(){", "chmod -R 777 /"]
    for pattern in blocked:
        if pattern in cmd:
            raise ValueError(f"Blocked dangerous command pattern: {pattern}")
    return _run_shell(cmd, timeout=action.get("timeout", 60))


def exec_open_url(action: dict) -> str:
    """Open a URL in default browser."""
    url = action.get("target", "")
    if not url.startswith(("http://", "https://")):
        raise ValueError("Invalid URL")
    return _run_shell(f"open {shlex.quote(url)}")


def exec_send_notification(action: dict) -> str:
    """Send a macOS notification."""
    title = action.get("description", "Hayula Nabdh")[:100].replace('"', "'")
    msg = action.get("target", "")[:200].replace('"', "'")
    script = f'display notification "{msg}" with title "{title}"'
    return _run_shell(f"osascript -e {shlex.quote(script)}")


def exec_type_text(action: dict) -> str:
    """Type text into the frontmost application (needs Accessibility)."""
    text = action.get("description", "")
    if not text:
        raise ValueError("No text to type")
    # Escape for AppleScript
    escaped = text.replace("\\", "\\\\").replace('"', '\\"')
    script = f'tell application "System Events" to keystroke "{escaped}"'
    return _run_shell(f"osascript -e {shlex.quote(script)}")


def exec_key_combo(action: dict) -> str:
    """Send a key combination (e.g., 'cmd+c', 'cmd+shift+n')."""
    combo = action.get("target", "")
    if not combo:
        raise ValueError("No key combo specified")
    # Parse "cmd+shift+n" -> key code 8 using cmd, shift down
    parts = combo.lower().split("+")
    key = parts[-1]
    modifiers = parts[:-1]

    # Map modifiers to AppleScript
    mod_map = {"cmd": "command down", "shift": "shift down", "opt": "option down", "ctrl": "control down"}
    as_mods = ", ".join(mod_map.get(m, "") for m in modifiers if m in mod_map)

    # Common key mappings
    key_map = {
        "c": "c", "v": "v", "x": "x", "z": "z", "a": "a", "s": "s", "p": "p",
        "n": "n", "o": "o", "t": "t", "w": "w", "f": "f", "l": "l",
        "return": "return", "enter": "return", "tab": "tab", "space": "space",
        "escape": "escape", "delete": "delete", "up": "up arrow", "down": "down arrow",
        "left": "left arrow", "right": "right arrow",
    }
    as_key = key_map.get(key, key)

    script = f'tell application "System Events" to keystroke "{as_key}" using {{{as_mods}}}'
    return _run_shell(f"osascript -e {shlex.quote(script)}")


EXECUTORS = {
    "applescript": exec_applescript,
    "shell": exec_shell,
    "open_url": exec_open_url,
    "notification": exec_send_notification,
    "type_text": exec_type_text,
    "key_combo": exec_key_combo,
}


def list_executors() -> list:
    return list(EXECUTORS.keys())