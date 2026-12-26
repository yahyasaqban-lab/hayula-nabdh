#!/usr/bin/env python3
"""Watcher plugins — each returns a list of findings (dicts).

A finding: {"source": str, "title": str, "detail": str, "needs_action": bool, "severity": "info"|"warn"|"urgent"}
"""
import json
import subprocess
import urllib.request
from datetime import datetime, timedelta, timezone

GITEA = "https://git.hayula.xyz"
HF_API = "https://huggingface.co/api"


def _curl_json(url: str, token: str = None):
    args = ["curl", "-s", "--max-time", "20"]
    if token:
        args += ["-H", f"Authorization: token {token}"]
    args.append(url)
    r = subprocess.run(args, capture_output=True, text=True, timeout=30)
    try:
        return json.loads(r.stdout)
    except Exception:
        return None


def watch_gitea_issues(token: str) -> list:
    """New/updated issues across hayula repos in last 24h."""
    findings = []
    repos = _curl_json(f"{GITEA}/api/v1/user/repos?limit=100", token) or []
    if not isinstance(repos, list):
        return [{"source": "gitea", "title": "repos API error", "detail": str(repos)[:100], "needs_action": False, "severity": "warn"}]
    cutoff = (datetime.now(timezone.utc) - timedelta(hours=24)).isoformat()
    for repo in repos:
        if not isinstance(repo, dict) or "full_name" not in repo:
            continue
        issues = _curl_json(
            f"{GITEA}/api/v1/repos/{repo['full_name']}/issues?state=open&type=issues&limit=10",
            token,
        ) or []
        if not isinstance(issues, list):
            continue
        for i in issues:
            if not isinstance(i, dict):
                continue
            # Client-side date filter (this Gitea version ignores "since")
            updated = i.get('updated_at', '')
            if updated and updated < cutoff:
                continue
            findings.append({
                "source": "gitea",
                "title": f"#{i.get('number')} {i.get('title', '?')}",
                "detail": f"{repo['name']}: updated {i.get('updated_at', '?')[:10]}",
                "needs_action": False,
                "severity": "info",
            })
    return findings


def watch_hf_models(org: str = "hayulalab") -> list:
    """New models pushed to the org in last 24h."""
    data = _curl_json(f"{HF_API}/models?author={org}&sort=lastModified&direction=-1&limit=10") or []
    findings = []
    cutoff = datetime.now(timezone.utc) - timedelta(hours=24)
    for m in data:
        modified = m.get("lastModified", "")
        if modified:
            try:
                dt = datetime.fromisoformat(modified.replace("Z", "+00:00"))
                if dt > cutoff:
                    findings.append({
                        "source": "huggingface",
                        "title": m["id"],
                        "detail": f"updated {modified[:10]}",
                        "needs_action": False,
                        "severity": "info",
                    })
            except ValueError:
                pass
    return findings


def watch_gitea_stars(token: str) -> list:
    """Check for new stars on key repos (simple count change)."""
    findings = []
    for repo_name in ["hayula-ide", "hayula-bounty"]:
        r = _curl_json(f"{GITEA}/api/v1/repos/y7/{repo_name}", token)
        if r and "stars" in r:
            findings.append({
                "source": "gitea",
                "title": f"{repo_name}: {r['stars']} stars",
                "detail": f"forks: {r.get('forks', 0)}",
                "needs_action": False,
                "severity": "info",
            })
    return findings


WATCHERS = {
    "gitea_issues": lambda cfg: watch_gitea_issues(cfg.get("gitea_token", "")),
    "hf_models": lambda cfg: watch_hf_models(cfg.get("hf_org", "hayulalab")),
    "gitea_stars": lambda cfg: watch_gitea_stars(cfg.get("gitea_token", "")),
}


def run_watchers(config: dict, enabled: list = None) -> list:
    all_findings = []
    for name, fn in WATCHERS.items():
        if enabled and name not in enabled:
            continue
        try:
            all_findings.extend(fn(config))
        except Exception as e:
            all_findings.append({
                "source": name,
                "title": "watcher error",
                "detail": str(e)[:200],
                "needs_action": False,
                "severity": "warn",
            })
    return all_findings