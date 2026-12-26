#!/usr/bin/env python3
"""Hayula Nabdh (هيولى نبض) CLI — proactive local agent + Muse mobile hub.

Commands:
  serve              Start Mobile PWA + REST API server
  status             System status, models, spaces, goals & Hayula Stack
  brief              Generate morning pulse brief
  watch              Run all watchers + connectors
  midday             Mid-day proactive check (respects quiet hours)
  spaces             List or build Muse Spaces (`nabdh spaces --build "..."`)
  goals              List or add proactive goals (`nabdh goals --add "..."`)
  network            Check Hayula Stack & Ticket bridge status
  act <kind> <desc>  Queue action with safety check + auto-approve
  pending            List pending approvals
  approve <id>       Approve action
  reject <id>        Reject action
  task <goal>        Queue background browser task
  tasks              List browser tasks
  handoff <id>       Take over a browser task
  handback <id>      Return control to Nabdh
  screen             Capture + analyze screen via local VLM
  safety <text>      Scan text for sensitive data
  connectors         List connectors and permissions
  rule <kind> allow|deny  Manage standing rules
"""
import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from nabdh import (
    __version__,
    auto_approve,
    brief,
    browser_tasks,
    connectors,
    core,
    executor,
    goals,
    midday,
    network,
    safety,
    screen,
    server,
    spaces,
    watchers,
)


def main():
    p = argparse.ArgumentParser(
        prog="nabdh",
        description=f"🐉 Hayula Nabdh (هيولى نبض) v{__version__} — Local Personal AI Agent",
    )
    sub = p.add_subparsers(dest="cmd")

    s_serve = sub.add_parser("serve", help="Start Mobile PWA + REST API server")
    s_serve.add_argument("--host", default="127.0.0.1")
    s_serve.add_argument("--port", type=int, default=server.DEFAULT_PORT)
    s_serve.add_argument("--lan", action="store_true", help="Bind to single private LAN IP (mandatory API key auth)")
    s_serve.add_argument("--allow-wildcard", action="store_true", help="Explicitly allow 0.0.0.0 / :: wildcard bind")

    sub.add_parser("status", help="System & agent status")
    sub.add_parser("brief", help="Generate morning pulse brief")
    sub.add_parser("watch", help="Run watchers + connectors once")

    s_mid = sub.add_parser("midday", help="Run mid-day proactive check")
    s_mid.add_argument("--force", action="store_true")

    s_sp = sub.add_parser("spaces", help="List or build Spaces")
    s_sp.add_argument("--build", help="Prompt to build a new Space")

    s_gl = sub.add_parser("goals", help="List or create proactive goals")
    s_gl.add_argument("--add", help="Goal title")
    s_gl.add_argument("--cadence", default="once")

    sub.add_parser("network", help="Show Hayula Stack & Ticket network status")

    s_act = sub.add_parser("act", help="Queue an action")
    s_act.add_argument("kind")
    s_act.add_argument("description")
    s_act.add_argument("--target", default="")

    s_pend = sub.add_parser("pending", help="List pending actions")
    s_pend.add_argument("--triage", action="store_true")

    s_app = sub.add_parser("approve", help="Approve pending action")
    s_app.add_argument("id")

    s_rej = sub.add_parser("reject", help="Reject pending action")
    s_rej.add_argument("id")

    s_task = sub.add_parser("task", help="Queue background browser task")
    s_task.add_argument("goal")
    s_task.add_argument("--context", default="")

    sub.add_parser("tasks", help="List browser tasks")

    s_ho = sub.add_parser("handoff", help="Take over a task")
    s_ho.add_argument("id")

    s_hb = sub.add_parser("handback", help="Return task to Nabdh")
    s_hb.add_argument("id")
    s_hb.add_argument("--notes", default="")

    s_scr = sub.add_parser("screen", help="Analyze current screen")
    s_scr.add_argument("-q", "--question", default=None)

    s_saf = sub.add_parser("safety", help="Scan text for sensitive data")
    s_saf.add_argument("text")

    sub.add_parser("connectors", help="List connectors")

    s_rule = sub.add_parser("rule", help="Set standing rule")
    s_rule.add_argument("kind")
    s_rule.add_argument("decision", choices=["allow", "deny"])

    args = p.parse_args()

    if args.cmd == "serve":
        server.start_server(args.port, host=args.host, lan=args.lan, allow_wildcard=args.allow_wildcard)
    elif args.cmd == "status":
        print(json.dumps(server.api_status(), indent=2, ensure_ascii=False))
    elif args.cmd == "brief":
        cfg = server.load_config()
        findings = watchers.run_watchers(cfg) + connectors.run_connectors(cfg)
        print(brief.generate_brief(findings))
    elif args.cmd == "watch":
        cfg = server.load_config()
        findings = watchers.run_watchers(cfg) + connectors.run_connectors(cfg)
        print(json.dumps(findings, indent=2, ensure_ascii=False))
    elif args.cmd == "midday":
        res = midday.midday_check(server.load_config(), force=args.force)
        print(midday.format_alert(res) if res.get("notify") else f"✅ Quiet: {res.get('summary', res.get('reason'))}")
    elif args.cmd == "spaces":
        if args.build:
            sp = spaces.generate_space_from_prompt(args.build)
            print(f"✨ Built Space: {sp['title']} ({sp['slug']})")
        else:
            for sp in spaces.list_spaces():
                pin = "📌" if sp.get("pinned") else "  "
                print(f"{pin} {sp['slug']:18} | {sp['title']} ({sp['stats']['done']}/{sp['stats']['total']})")
    elif args.cmd == "goals":
        if args.add:
            g = goals.create_goal(args.add, cadence=args.cadence)
            print(f"🎯 Created Goal: {g['id']} — {g['title']}")
        else:
            for g in goals.list_goals():
                print(f"🎯 {g['id']} [{g['status']}] {g['progress']}% — {g['title']}")
    elif args.cmd == "network":
        for node in network.probe_stack():
            dot = "🟢" if node["online"] else "⚪"
            print(f"{dot} {node['name']:18} :{node['port']} — {node['role']}")
    elif args.cmd == "act":
        res = server.api_act({"kind": args.kind, "description": args.description, "target": args.target})
        print(json.dumps(res, indent=2, ensure_ascii=False))
    elif args.cmd == "pending":
        acts = core.pending_actions()
        if not acts:
            print("No pending actions.")
        for a in acts:
            print(f"• {a['id']} [{a['kind']}] {a['description']}")
            if args.triage:
                print(f"  AI triage: {brief.triage_action(a)}")
    elif args.cmd == "approve":
        print("✅ Approved" if core.resolve_action(args.id, True) else "❌ Not found")
    elif args.cmd == "reject":
        print("✗ Rejected" if core.resolve_action(args.id, False) else "❌ Not found")
    elif args.cmd == "task":
        tid = browser_tasks.queue_browser_task(args.goal, args.context)
        print(f"Queued {tid}")
    elif args.cmd == "tasks":
        for t in browser_tasks.list_tasks():
            print(f"• {t['id']} [{t['status']}] {t['goal']}")
    elif args.cmd == "handoff":
        print("🤝 Taken over" if browser_tasks.handoff_takeover(args.id) else "❌ Not found")
    elif args.cmd == "handback":
        print("🔄 Returned to Nabdh" if browser_tasks.handoff_return(args.id, args.notes) else "❌ Not found")
    elif args.cmd == "screen":
        print(json.dumps(screen.get_screen_state(args.question), indent=2, ensure_ascii=False))
    elif args.cmd == "safety":
        hits = safety.scan_text(args.text)
        print(json.dumps({"safe": not hits, "findings": hits}, indent=2, ensure_ascii=False))
    elif args.cmd == "connectors":
        for c in connectors.list_connectors_detailed():
            mark = "✅" if c["connected"] else "○"
            print(f"{mark} {c['name']:12} [{c['mode']}] — {c['desc']}")
    elif args.cmd == "rule":
        st = core.load_state()
        rules = [r for r in st.get("standing_rules", []) if r.get("kind") != args.kind]
        rules.append({"kind": args.kind, "allow": args.decision == "allow"})
        st["standing_rules"] = rules
        core.save_state(st)
        print(f"✅ Rule saved: {args.kind} -> {args.decision}")
    else:
        p.print_help()


if __name__ == "__main__":
    main()