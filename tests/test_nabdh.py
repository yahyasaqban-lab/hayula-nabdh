#!/usr/bin/env python3
"""Comprehensive unit & HTTP API integration tests for Hayula Nabdh (هيولى نبض)."""
import json
import os
import socket
import tempfile
import threading
import urllib.error
import urllib.request
from pathlib import Path

import pytest


@pytest.fixture
def isolated_env(monkeypatch):
    tmp = tempfile.mkdtemp(prefix="nabdh-test-")
    monkeypatch.setenv("NABDH_HOME", tmp)
    monkeypatch.delenv("NABDH_NO_AUTH", raising=False)
    # Use unreachable Ollama port so tests run fast & deterministically without network
    monkeypatch.setenv("NABDH_OLLAMA_URL", "http://127.0.0.1:1")
    return Path(tmp)


def _free_port() -> int:
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


def _req(base: str, path: str, method: str = "GET", body: dict | None = None, headers: dict | None = None):
    data = json.dumps(body).encode("utf-8") if body is not None else None
    hdrs = dict(headers or {})
    if data is not None:
        hdrs.setdefault("Content-Type", "application/json")
    req = urllib.request.Request(f"{base}{path}", data=data, headers=hdrs, method=method)
    with urllib.request.urlopen(req, timeout=5) as resp:
        raw = resp.read().decode("utf-8")
        return resp.status, json.loads(raw) if raw.startswith(("{", "[")) else raw


def test_core_approvals_rules_and_activity(isolated_env):
    from nabdh import core

    aid = core.queue_action({"kind": "send_email", "description": "Send launch memo"})
    assert aid.startswith("act-")
    assert len(core.pending_actions()) == 1

    assert core.resolve_action(aid, True) is True
    assert len(core.pending_actions()) == 0

    activity = core.list_activity(10)
    assert any(ev["kind"] == "approval_approved" for ev in activity)

    st = core.load_state()
    st["standing_rules"] = [{"kind": "hf_check", "allow": True}]
    core.save_state(st)
    assert core.check_standing_rules({"kind": "hf_check"}) is True
    assert core.check_standing_rules({"kind": "send_email"}) is False


def test_muse_spaces_and_goals(isolated_env):
    from nabdh import goals, spaces

    initial = spaces.list_spaces()
    assert len(initial) >= 3

    built = spaces.generate_space_from_prompt("Monthly Budget & Travel Deals")
    assert built["kind"] == "budget"
    assert built["pinned"] is True

    updated = spaces.add_item(built["slug"], "Flight tickets", meta="Riyadh", amount=320)
    assert updated is not None
    assert updated["stats"]["spent"] >= 320

    item_id = updated["items"][-1]["id"]
    toggled = spaces.toggle_item(built["slug"], item_id)
    assert any(it["id"] == item_id and it["done"] for it in toggled["items"])

    g = goals.create_goal("Prepare Hayula Nabdh v1 release", cadence="weekly")
    assert g["progress"] == 0
    g2 = goals.toggle_step(g["id"], g["steps"][0]["id"])
    assert g2["progress"] > 0


def test_connectors_permissions_and_revoke(isolated_env):
    from nabdh import connectors

    connectors._save_token("gmail", "secret-token-123", mode="ask")
    assert "gmail" in connectors.list_connectors()

    updated = connectors.set_connector_permission("gmail", mode="read_only", enabled=True)
    assert updated["mode"] == "read_only"

    assert connectors.revoke_connector("gmail") is True
    assert "gmail" not in connectors.list_connectors()


def test_http_server_full_workflow(isolated_env):
    from nabdh import server

    port = _free_port()
    srv = server.start_server(port=port, background=True, host="127.0.0.1")
    base = f"http://127.0.0.1:{port}"
    try:
        # 1. Static PWA assets & HTML
        code, html = _req(base, "/")
        assert code == 200
        assert "Hayula Nabdh" in html
        code, manifest = _req(base, "/manifest.webmanifest")
        assert code == 200
        assert "Nabdh" in manifest["name"]

        # 2. Auth status & Bootstrap
        code, auth_st = _req(base, "/api/auth/status")
        assert code == 200 and auth_st["enabled"] is False

        code, boot = _req(base, "/api/bootstrap")
        assert code == 200
        assert len(boot["spaces"]) >= 3
        assert len(boot["profile"]["widgets"]) >= 5
        assert len(boot["network"]["stack"]) >= 5

        # 3. Chat Muse intent: create Space directly from chat
        code, chat_res = _req(base, "/api/chat", "POST", {"message": "build space: Riyadh Trip Planner", "lang": "en"})
        assert code == 200
        assert "created_space" in chat_res
        assert chat_res["created_space"]["kind"] == "planner"

        # 4. Tickets creation & status update
        code, tkt_res = _req(base, "/api/tickets", "POST", {"title": "Verify mobile widget grid", "dept": "dev", "severity": "high"})
        assert code == 201
        tid = tkt_res["ticket"]["id"]
        code, upd_tkt = _req(base, f"/api/tickets/{tid}/status", "POST", {"status": "closed"})
        assert code == 200 and upd_tkt["ticket"]["status"] == "closed"

        # 5. Browser task + Handoff + Handback
        code, task_res = _req(base, "/api/task", "POST", {"goal": "Research local NPU laptops"})
        assert code == 200
        task_id = task_res["id"]
        code, ho = _req(base, f"/api/tasks/{task_id}/handoff", "POST", {})
        assert code == 200 and ho["ok"] is True
        code, hb = _req(base, f"/api/tasks/{task_id}/handback", "POST", {"notes": "Logged in"})
        assert code == 200 and hb["ok"] is True

        # 6. Profile & custom widget persistence
        code, prof = _req(base, "/api/profile", "POST", {"agent_name": "Nabdh Prime", "language": "en"})
        assert code == 200 and prof["profile"]["agent_name"] == "Nabdh Prime"

        # 7. Fixed POST /api/security/unban endpoint
        code, unban_res = _req(base, "/api/security/unban", "POST", {"ip": "203.0.113.10"})
        assert code == 200 and unban_res["ok"] is True

        # 8. API Key enforcement
        code, key_res = _req(base, "/api/auth/key", "POST", {"name": "iphone"})
        assert code == 200 and key_res["key"].startswith("nabdh_")
        api_key = key_res["key"]

        with pytest.raises(urllib.error.HTTPError) as exc:
            _req(base, "/api/status")
        assert exc.value.code == 401

        code, authed = _req(base, "/api/status", headers={"X-API-Key": api_key})
        assert code == 200 and authed["app"] == "Hayula Nabdh"
    finally:
        srv.shutdown()
        srv.server_close()


def test_security_bind_remote_auth_and_cors(isolated_env, monkeypatch):
    from nabdh import auth, server

    # 1. Wildcard 0.0.0.0 / :: must be refused by default
    with pytest.raises(ValueError, match="wildcard"):
        server.resolve_bind_host(host="0.0.0.0")
    with pytest.raises(ValueError, match="wildcard"):
        server.resolve_bind_host(host="::")

    # 2. Remote/tunnel traffic is blocked when no API key exists, even if NABDH_NO_AUTH=1
    monkeypatch.setenv("NABDH_NO_AUTH", "1")
    port = _free_port()
    srv = server.start_server(port=port, background=True, host="127.0.0.1")
    base = f"http://127.0.0.1:{port}"
    try:
        with pytest.raises(urllib.error.HTTPError) as exc:
            _req(base, "/api/status", headers={"CF-Connecting-IP": "198.51.100.42"})
        assert exc.value.code == 403

        # Once a key exists, remote request without key gets 401 (NABDH_NO_AUTH ignored)
        key = auth.generate_key("phone")
        with pytest.raises(urllib.error.HTTPError) as exc2:
            _req(base, "/api/status", headers={"CF-Connecting-IP": "198.51.100.42"})
        assert exc2.value.code == 401

        # With valid API key, remote request succeeds
        code, body = _req(base, "/api/status", headers={"CF-Connecting-IP": "198.51.100.42", "X-API-Key": key})
        assert code == 200 and body["app"] == "Hayula Nabdh"

        # 3. Untrusted CORS Origin must NOT receive Access-Control-Allow-Origin
        req = urllib.request.Request(
            f"{base}/api/status",
            headers={"Origin": "https://evil.example", "X-API-Key": key},
        )
        with urllib.request.urlopen(req, timeout=5) as resp:
            assert resp.headers.get("Access-Control-Allow-Origin") is None
    finally:
        srv.shutdown()
        srv.server_close()


def test_connector_three_phase_discovery_and_rich_ui(isolated_env):
    from pathlib import Path

    from nabdh import connectors, paths

    # 1. Simulate interrupted run (first connector succeeds, second crashes -> checkpoint kept)
    def ok_github(_cfg):
        return [
            {"source": "github", "title": "PR #42: Add Playwright runtime", "detail": "review_requested"},
            {"source": "github", "title": "Leak sk-1234567890abcdefghijklmnop", "detail": "should be blocked"},
        ]

    def failing_cal(_cfg):
        raise RuntimeError("temporary network timeout")

    res1 = connectors.build_connector_knowledge(
        {},
        enabled=["github", "calendar"],
        watchers={"github": ok_github, "calendar": failing_cal},
        resume=True,
    )
    assert res1["connectors_scanned"] == ["github"]
    assert res1["items_discovered"] == 1
    assert res1["items_blocked_sensitive"] == 1
    assert res1["checkpoint_cleaned"] is False
    assert (paths.get_dir("connectors") / "discovery_checkpoint.json").exists()

    # 2. Resume after calendar recovers -> github skipped from checkpoint, calendar runs, checkpoint cleaned
    calls = {"github": 0}

    def counted_github(cfg):
        calls["github"] += 1
        return ok_github(cfg)

    def ok_cal(_cfg):
        return [{"source": "calendar", "title": "Weekly Architecture Sync", "detail": "starts 2026-12-28T09:00"}]

    res2 = connectors.build_connector_knowledge(
        {},
        enabled=["github", "calendar"],
        watchers={"github": counted_github, "calendar": ok_cal},
        resume=True,
    )
    assert calls["github"] == 0  # resumed from checkpoint without re-querying github
    assert res2["checkpoint_cleaned"] is True
    assert not (paths.get_dir("connectors") / "discovery_checkpoint.json").exists()

    eng_md = (paths.get_dir("knowledge") / "engineering" / "KNOWLEDGE.md").read_text(encoding="utf-8")
    cal_md = (paths.get_dir("knowledge") / "schedule" / "KNOWLEDGE.md").read_text(encoding="utf-8")
    assert "PR #42" in eng_md and "sk-1234567890" not in eng_md
    assert "Weekly Architecture Sync" in cal_md

    # 3. Verify Rich UI renderer asset is bundled and referenced in index.html
    web_dir = Path(connectors.__file__).resolve().parent / "web"
    assert (web_dir / "rich-ui.js").is_file()
    assert "/static/rich-ui.js" in (web_dir / "index.html").read_text(encoding="utf-8")

