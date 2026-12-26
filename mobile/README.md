# 📱 Hayula Nabdh Mobile (Flutter)

Native Android & iOS companion client for **Hayula Nabdh (هيولى نبض)** — connects to your local Nabdh Python server over Termux (`http://127.0.0.1:8777`), LAN (`http://<PC-IP>:8777`), or Cloudflare Tunnel (`https://nabdh.yourname.com`).

## Quick Start

```bash
cd mobile
flutter create . --platforms=android,ios --org xyz.hayula.nabdh
flutter pub get
flutter run
```

## Enabling Native OS Home-Screen Widgets

1. Uncomment `home_widget` in `pubspec.yaml` and run `flutter pub get`.
2. Add an Android `AppWidgetProvider` (Glance / XML) or iOS `WidgetKit` extension reading the keys exposed by [`HomeWidgetSnapshot.toWidgetPayload()`](lib/services/home_widget_bridge.dart):
   - `nabdh_agent_name`
   - `nabdh_pending_approvals`
   - `nabdh_active_goals`
   - `nabdh_spaces_count`
   - `nabdh_online_nodes`
   - `nabdh_brief_preview`

## Zero-Install Mobile Option (PWA)

Don't want to compile an APK/IPA right now? Start the server safely on your single private LAN IP (auto-enforces API key auth) or keep it on `127.0.0.1` behind Tailscale / Cloudflare Tunnel:

```bash
python3 app.py --headless --lan
```

Then open `http://<YOUR-PRIVATE-LAN-IP>:8777` in Safari (iOS) or Chrome (Android), enter your key from `~/.nabdh/api_keys.json`, and tap **Add to Home Screen**.
