"""Centralized data directory and configuration paths for Hayula Nabdh (هيولى نبض)."""
import os
from pathlib import Path


def get_home() -> Path:
    """Return the active Hayula Nabdh home directory, creating it if needed.

    Respects `NABDH_HOME` (or legacy `DUET_HOME` for backward compatibility).
    Defaults to `~/.nabdh`.
    """
    raw = os.environ.get("NABDH_HOME") or os.environ.get("DUET_HOME")
    home = Path(raw).expanduser() if raw else (Path.home() / ".nabdh")
    home.mkdir(parents=True, exist_ok=True)
    return home


def get_subpath(*parts: str, mkdir_parent: bool = True) -> Path:
    """Resolve a path inside the active Nabdh home directory."""
    target = get_home().joinpath(*parts)
    if mkdir_parent:
        target.parent.mkdir(parents=True, exist_ok=True)
    return target


def get_dir(*parts: str) -> Path:
    """Resolve and create a subdirectory inside the active Nabdh home directory."""
    target = get_home().joinpath(*parts)
    target.mkdir(parents=True, exist_ok=True)
    return target
