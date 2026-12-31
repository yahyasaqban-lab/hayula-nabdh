<p align="center">
  <img src="docs/brand/x-header.png" alt="Hayula AI Lab — Matter takes form." width="100%">
</p>

# Hayula Nabdh · هيولى نبض

**Matter takes form.** · **المادة تأخذ شكلها** — *Sovereign, local-first AI*

**Pulse — A local-first personal AI agent for mobile & desktop by Hayula AI Lab.**  
Combines proactive background briefings, watchers, and approval gates with **Muse-style mobile widgets, generative Spaces, an expressive Voice Avatar, Goal Action Plans, and Hayula Agent Network coordination**. Zero cloud required.

**نبض — وكيلك الشخصي المحلي للجوال وسطح المكتب من مختبر هيولى للذكاء الاصطناعي.**  
يجمع بين الملخصات الاستباقية وبوابة الموافقات، وبين **ودجات الجوال القابلة للتخصيص، المساحات التفاعلية (Spaces)، الأفاتار الصوتي الحي، خطط الأهداف، وشبكة وكلاء هيولى وتذاكرها** — يعمل محلياً بالكامل بدون سحابة.

<p align="center">
  <img src="docs/brand/four-part-bar.svg" alt="" width="100%" height="6">
</p>

## ✨ What's Inside

| Capability | Details |
| :--- | :--- |
| ⊞ **Mobile Widget Grid (PWA)** | Installable on iOS, Android, Termux & Desktop. Toggle, reorder, and resize widgets (`Pulse & Voice`, `Morning Brief`, `Approvals`, `Goals Ring`, `Pinned Spaces`, `Hayula Network`, `Tickets`, `Activity Feed`) |
| ✨ **Muse Spaces Builder** | Describe any tracker, budget, trip planner, deals watch, or mood board in chat or Spaces — Nabdh builds & pins an interactive Space immediately |
| 🎙️ **Expressive Voice Avatar** | Reactive voice avatar with `idle`, `listening`, `thinking`, and `speaking` states, Web Speech dictation & spoken replies |
| 🎯 **Proactive Goals & Handoff** | Multi-step action plans with live progress rings, background browser tasks, and Take Over / Hand Back handoff protocol |
| 🛡️ **Approval Gate & Safety Guard** | One-tap approve/reject cards, AI auto-approve classifier, standing rules, 9-pattern PII/secret redactor, per-connector permissions (`read_only` / `ask` / `auto`) & one-tap revoke |
| 🕸️ **Hayula Agent Network** | Live bridge to **Local AI Studio (`:8080`)**, **Ollama (`:11434`)**, **Hayula Agents (`:5050`)**, **Uta (`:8765` / A2A `:8650`)**, **Hayula Ticket (`:9042`)**, and trusted peer agents |
| 📱 **Native Mobile Companion** | Included Flutter mobile app scaffold in [`mobile/`](mobile/README.md) with OS Home-Screen Widget snapshot bridge (`Android Glance` / `iOS WidgetKit`) |
| 🌍 **Arabic-First Bilingual** | Instant `العربية (RTL)` ↔ `English (LTR)` switcher in Deep Charcoal (`#111827`), Warm Cream (`#FAF8F4`), and Hayula heat accents (`#EF4444`, `#F97316`, `#FACC15`) |

---

## 🚀 Quick Start

```bash
# Run on desktop (binds 127.0.0.1 only)
python3 app.py

# Run headless on localhost (recommended with Tailscale, Cloudflare Tunnel, or SSH tunnel)
python3 app.py --headless --port 8777

# Or bind ONLY to your single private LAN IP (auto-generates & enforces an API key; never binds 0.0.0.0)
python3 app.py --headless --lan --port 8777

# Or via CLI
python3 -m nabdh.cli serve --lan --port 8777
python3 -m nabdh.cli status
python3 -m nabdh.cli spaces --build "Monthly Budget & Deals"
python3 -m nabdh.cli goals --add "Monitor Mac Studio prices"
python3 -m nabdh.cli network
```

State lives in `~/.nabdh/` (override with `NABDH_HOME`).

---

## 📱 Running Safely on Your Phone

1. **Recommended — Localhost + Private Tunnel (Zero LAN Exposure)**: Keep Nabdh bound to `127.0.0.1:8777` and reach it from your phone over **Tailscale**, **Cloudflare Tunnel**, or **SSH port-forwarding** with an API key (`~/.nabdh/api_keys.json`).
2. **Trusted Home Wi-Fi (`--lan`)**: Run `python3 app.py --headless --lan` — Nabdh refuses wildcard `0.0.0.0` binds by default, binds only your single private LAN IPv4 address, and automatically enforces API key authentication + rate limiting + IP auto-ban.
3. **Android Termux**: Run `python3 app.py --headless` on-device (`127.0.0.1:8777`) and tap **Add to Home Screen**.
4. **Native Flutter App**: See [`mobile/README.md`](mobile/README.md) to build the Android/iOS app and enable native OS home-screen widgets.

---

## 🧪 Tests

```bash
python3 -m pytest -v
```

Part of the **Hayula AI Lab** sovereign, local-first AI stack.

<p align="center">
  <img src="docs/brand/tabooq-walk-dark.gif" alt="Tabooq walking" width="208">
</p>
