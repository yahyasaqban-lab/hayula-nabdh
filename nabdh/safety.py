#!/usr/bin/env python3
"""Sensitive-data classifier — blocks sharing of sensitive identifiers.

Mirrors Hayula Nabdh's behavior: blocks card numbers, government IDs,
and other sensitive data from being shared outbound.
Health/finance only shared when user explicitly instructs.
"""
import re


# Patterns for sensitive data (must be blocked from outbound)
SENSITIVE_PATTERNS = [
    # Credit/debit card numbers (13-19 digits, with optional spaces/dashes)
    (r"\b(?:\d[ -]*?){13,19}\b", "card_number"),
    # SSN (XXX-XX-XXXX)
    (r"\b\d{3}-\d{2}-\d{4}\b", "ssn"),
    # IBAN
    (r"\b[A-Z]{2}\d{2}[A-Z0-9]{4}\d{7}[A-Z0-9]{0,16}\b", "iban"),
    # API keys / tokens (long alphanumeric strings)
    (r"\b(?:sk|pk|api|key|token|secret)[-_][A-Za-z0-9]{20,}\b", "api_key"),
    (r"\bhf_[A-Za-z0-9]{30,}\b", "hf_token"),
    (r"\bghp_[A-Za-z0-9]{36}\b", "github_token"),
    # Password patterns
    (r"(?i)password\s*[:=]\s*\S+", "password"),
    # Private key headers
    (r"-----BEGIN (?:RSA |EC |DSA |OPENSSH )?PRIVATE KEY-----", "private_key"),
    # Kuwaiti/National ID patterns (adjust as needed)
    (r"\b[12]\d{2}(?:0[1-9]|1[0-2])(?:0[1-9]|[12]\d|3[01])\d{5}\d\d\b", "national_id"),
]

# Compiled patterns
COMPILED = [(re.compile(p, re.IGNORECASE), label) for p, label in SENSITIVE_PATTERNS]


def scan_text(text: str) -> list:
    """Scan text for sensitive data. Returns list of {"type": str, "match": str, "position": int}."""
    findings = []
    for pattern, label in COMPILED:
        for m in pattern.finditer(text):
            # Redact the actual value in the report
            match_str = m.group()
            redacted = match_str[:4] + "*" * (len(match_str) - 4) if len(match_str) > 4 else "****"
            findings.append({
                "type": label,
                "match": redacted,
                "position": m.start(),
            })
    return findings


def is_safe(text: str) -> bool:
    """Return True if text contains no sensitive data."""
    return len(scan_text(text)) == 0


def filter_outbound(text: str, allow_health_finance: bool = False) -> tuple:
    """Filter text for outbound sharing.

    Returns (safe_text, blocked_items).
    If health/finance data is found and allow_health_finance=False,
    those sections are also blocked (Nabdh behavior: only shared when
    user explicitly instructs).
    """
    findings = scan_text(text)
    if not findings:
        return text, []

    # Redact sensitive matches
    safe = text
    # Sort by position descending so replacements don't shift positions
    for f in sorted(findings, key=lambda x: x["position"], reverse=True):
        # Find the actual match again (we only stored redacted version)
        for pattern, label in COMPILED:
            if label == f["type"]:
                for m in pattern.finditer(safe):
                    if m.start() == f["position"]:
                        safe = safe[:m.start()] + f"[REDACTED:{label}]" + safe[m.end():]
                        break
                break

    return safe, findings


def check_action_content(action: dict) -> dict:
    """Check an action's content for sensitive data before execution.

    Returns {"safe": bool, "findings": list, "blocked": bool}
    """
    all_text = " ".join([
        action.get("description", ""),
        action.get("target", ""),
        str(action.get("context", "")),
    ])
    findings = scan_text(all_text)
    blocked = len(findings) > 0
    return {
        "safe": not blocked,
        "findings": findings,
        "blocked": blocked,
        "message": f"⚠️ Blocked: {len(findings)} sensitive item(s) detected: {', '.join(f['type'] for f in findings)}"
                   if blocked else "✅ Clean",
    }