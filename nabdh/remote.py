#!/usr/bin/env python3
"""Remote client config generator for phones, laptops, and IDEs."""
import json

from nabdh import auth
from nabdh.paths import get_dir


def get_api_key() -> str:
    keys = auth._load_keys()
    if keys:
        return list(keys.keys())[0]
    return auth.generate_key("remote-client")


def generate_client_config(base_url: str = "", api_key: str = "") -> dict:
    if not base_url:
        base_url = "http://127.0.0.1:8777"
    if not api_key:
        api_key = get_api_key()

    return {
        "endpoint": f"{base_url}/api/chat",
        "api_key": api_key,
        "headers": {
            "X-API-Key": api_key,
            "Content-Type": "application/json",
        },
        "openai_compatible": {
            "base_url": f"{base_url}/v1",
            "api_key": api_key,
            "note": "OpenAI-compatible /v1/chat/completions endpoint",
        },
        "curl_examples": {
            "status": f'curl -H "X-API-Key: {api_key}" {base_url}/api/status',
            "brief": f'curl -H "X-API-Key: {api_key}" {base_url}/api/brief',
            "watch": f'curl -H "X-API-Key: {api_key}" {base_url}/api/watch',
            "chat": f'''curl -X POST -H "X-API-Key: {api_key}" -H "Content-Type: application/json" \\
  {base_url}/api/chat -d '{{"message": "hello", "model": "qwen4:35b-a3b"}}' ''',
        },
        "python_snippet": f'''import urllib.request, json

BASE = "{base_url}"
KEY = "{api_key}"

def nabdh_chat(message, model="qwen4:35b-a3b"):
    req = urllib.request.Request(
        f"{{BASE}}/api/chat",
        data=json.dumps({{"message": message, "model": model}}).encode(),
        headers={{"X-API-Key": KEY, "Content-Type": "application/json"}}
    )
    with urllib.request.urlopen(req, timeout=120) as r:
        return json.loads(r.read())

def nabdh_get(path):
    req = urllib.request.Request(f"{{BASE}}{{path}}", headers={{"X-API-Key": KEY}})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.loads(r.read())
''',
        "hayula_provider": {
            "type": "custom",
            "name": "hayula-nabdh",
            "base_url": f"{base_url}/v1",
            "api_key": api_key,
        },
    }


def generate_openai_endpoint_config(base_url: str = "", api_key: str = "") -> dict:
    if not base_url:
        base_url = "http://127.0.0.1:8777"
    if not api_key:
        api_key = get_api_key()

    return {
        "provider_name": "Hayula Nabdh (Local)",
        "api_base": f"{base_url}/v1",
        "api_key": api_key,
        "models": ["qwen4:35b-a3b", "qwen2.5:7b", "ds4flash:latest"],
        "compatible_with": [
            "Hayula Agents",
            "Hayula IDE",
            "Flutter Mobile App",
            "OpenAI Python SDK",
            "Continue.dev",
        ],
    }


def save_configs(base_url: str = "", api_key: str = "") -> dict:
    remote_dir = get_dir("remote")
    client = generate_client_config(base_url, api_key)
    openai_cfg = generate_openai_endpoint_config(base_url, api_key)

    (remote_dir / "client_config.json").write_text(json.dumps(client, indent=2), encoding="utf-8")
    (remote_dir / "openai_config.json").write_text(json.dumps(openai_cfg, indent=2), encoding="utf-8")
    (remote_dir / "nabdh.env").write_text(
        f"# Hayula Nabdh Remote Access\n"
        f"NABDH_BASE_URL={base_url}\n"
        f"NABDH_API_KEY={api_key}\n"
        f"OPENAI_BASE_URL={base_url}/v1\n"
        f"OPENAI_API_KEY={api_key}\n",
        encoding="utf-8",
    )
    return {"client": client, "openai": openai_cfg, "dir": str(remote_dir)}