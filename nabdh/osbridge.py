#!/usr/bin/env python3
"""Platform abstraction — screen capture, notifications, actions per OS.

macOS: screencapture + osascript (existing v0.2 code)
Windows: PowerShell screen capture + toast notifications
Linux: gnome-screenshot/import + notify-send
"""
import platform
import subprocess
import shlex
import shutil
from pathlib import Path
from typing import Optional

SYSTEM = platform.system()  # 'Darwin', 'Windows', 'Linux'
SCREENSHOT_PATH = Path("/tmp/nabdh-screen.png") if SYSTEM != "Windows" else Path("/tmp/nabdh-screen.png")


def capture_screen() -> Optional[bytes]:
    """Capture the primary display. Returns PNG bytes or None."""
    try:
        if SYSTEM == "Darwin":
            r = subprocess.run(["screencapture", "-x", str(SCREENSHOT_PATH)],
                               capture_output=True, timeout=10)
        elif SYSTEM == "Windows":
            ps = (
                "Add-Type -AssemblyName System.Windows.Forms;"
                "$b = [System.Windows.Forms.Screen]::PrimaryScreen.Bounds;"
                "Add-Type -AssemblyName System.Drawing;"
                "$img = New-Object System.Drawing.Bitmap($b.Width, $b.Height);"
                "$g = [System.Drawing.Graphics]::FromImage($img);"
                "$g.CopyFromScreen($b.Location, [System.Drawing.Point]::Empty, $b.Size);"
                f"$img.Save('{SCREENSHOT_PATH}');"
            )
            r = subprocess.run(["powershell", "-Command", ps],
                               capture_output=True, timeout=15)
        else:  # Linux
            if shutil.which("gnome-screenshot"):
                r = subprocess.run(["gnome-screenshot", "-f", str(SCREENSHOT_PATH)],
                                   capture_output=True, timeout=10)
            elif shutil.which("import"):  # ImageMagick
                r = subprocess.run(["import", "-window", "root", str(SCREENSHOT_PATH)],
                                   capture_output=True, timeout=10)
            elif shutil.which("spectacle"):
                r = subprocess.run(["spectacle", "-b", "-n", "-o", str(SCREENSHOT_PATH)],
                                   capture_output=True, timeout=10)
            else:
                return None
        if r.returncode == 0 and SCREENSHOT_PATH.exists():
            return SCREENSHOT_PATH.read_bytes()
    except Exception:
        pass
    return None


def send_notification(title: str, message: str) -> bool:
    """Send a desktop notification. Returns True on success."""
    try:
        if SYSTEM == "Darwin":
            script = f'display notification "{message[:200]}" with title "{title[:100]}"'
            r = subprocess.run(["osascript", "-e", script], capture_output=True, timeout=10)
        elif SYSTEM == "Windows":
            ps = (
                "[Windows.UI.Notifications.ToastNotificationManager, Windows.UI.Notifications, "
                "ContentType = Windows.UI.Notifications] | Out-Null;"
                "$t = [Windows.UI.Notifications.ToastTemplateType]::ToastText02;"
                "$x = [Windows.UI.Notifications.ToastNotificationManager]::GetXmlTemplate($t);"
                "$x.getElementsByTagName('text')[0].AppendChild($x.CreateTextNode(@'" + title[:80] + "')) | Out-Null;"
                "$x.getElementsByTagName('text')[1].AppendChild($x.CreateTextNode(@'" + message[:150] + "')) | Out-Null;"
                "$n = [Windows.UI.Notifications.ToastNotification]::new($x);"
                "[Windows.UI.Notifications.ToastNotificationManager]::CreateToastNotifier('Hayula Nabdh').Show($n);"
            )
            r = subprocess.run(["powershell", "-Command", ps], capture_output=True, timeout=15)
        else:
            if shutil.which("notify-send"):
                r = subprocess.run(["notify-send", title[:80], message[:200]],
                                   capture_output=True, timeout=10)
            else:
                return False
        return r.returncode == 0
    except Exception:
        return False


def get_window_info() -> list:
    """Get visible window titles."""
    try:
        if SYSTEM == "Darwin":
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
            r = subprocess.run(["osascript", "-e", script], capture_output=True, text=True, timeout=10)
            if r.returncode == 0:
                return [w.split("|") for w in r.stdout.strip().split("\n") if "|" in w]
        elif SYSTEM == "Windows":
            ps = (
                "Get-Process | Where-Object {$_.MainWindowTitle -ne ''} | "
                "Select-Object -First 20 ProcessName, MainWindowTitle | "
                "ForEach-Object { \"$($_.ProcessName)|$($_.MainWindowTitle)\" }"
            )
            r = subprocess.run(["powershell", "-Command", ps], capture_output=True, text=True, timeout=10)
            if r.returncode == 0:
                return [w.split("|", 1) for w in r.stdout.strip().split("\n") if "|" in w]
        elif SYSTEM == "Linux":
            if shutil.which("wmctrl"):
                r = subprocess.run(["wmctrl", "-l"], capture_output=True, text=True, timeout=10)
                if r.returncode == 0:
                    result = []
                    for line in r.stdout.strip().split("\n"):
                        parts = line.split(None, 4)
                        if len(parts) >= 5:
                            result.append([parts[1], parts[4]])  # [host, title]
                    return result[:20]
    except Exception:
        pass
    return []


def open_url(url: str) -> bool:
    """Open URL in default browser."""
    try:
        if SYSTEM == "Darwin":
            subprocess.run(["open", url], timeout=10)
        elif SYSTEM == "Windows":
            subprocess.run(["cmd", "/c", "start", "", url], timeout=10)
        else:
            subprocess.run(["xdg-open", url], timeout=10)
        return True
    except Exception:
        return False


def platform_info() -> dict:
    return {
        "os": SYSTEM,
        "os_version": platform.release(),
        "machine": platform.machine(),
        "python": platform.python_version(),
    }