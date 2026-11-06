#!/usr/bin/env python3
# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
"""Prove the redactor masks real secret shapes. Run: python3 test-redact.py"""
import sys, importlib.util
spec = importlib.util.spec_from_file_location("cap", "capture-day.py")
cap = importlib.util.module_from_spec(spec)
spec.loader.exec_module(cap)

CASES = [
    ("github classic PAT", "token is ghp_ABCdefGHIjklMNOpqrSTUvwx1234567890"),
    ("github fine PAT",    "github_pat_11ABCDEFG0aBcDeFgHiJkL_MnOpQrStUvWxYz0123456789"),
    ("anthropic key",      "ANTHROPIC_API_KEY=sk-ant-api03-AbCdEfGhIjKlMnOpQrSt"),
    ("openai key",         "OPENAI_API_KEY=sk-proj-AbCdEfGhIjKlMnOpQrStUvWxYz0123"),
    ("google key",         "AIzaSyD-1234567890abcdefghijklmnopqrstu"),
    ("aws access key",     "AKIAIOSFODNN7EXAMPLE"),
    ("slack token",        "xoxb-123456789012-1234567890123-AbCdEfGhIjKlMnOp"),
    ("bearer header",      "Authorization: Bearer abcdefghij0123456789ABCDEFGHIJK"),
    ("jwt",                "eyJhbGciOiJIUzI1NiJ9.eyJzdWIiOiIxMjM0NTY3ODkwIn0.dozjgNryP4J3jVmNHl0w5N"),
    ("pem private key",    "-----BEGIN RSA PRIVATE KEY-----\nMIIEowIBAAKCAQEA1234\nabcdef5678\n-----END RSA PRIVATE KEY-----"),
    ("ec private key",     "-----BEGIN EC PRIVATE KEY-----\nMHcCAQEEIB\n-----END EC PRIVATE KEY-----"),
    ("rpcpassword",        "rpcpassword=superSecretBchRpcPass99"),
    ("generic secret kv",  'DB_PASSWORD="aVeryLongPasswordValue12345"'),
    ("json secret",        '"api_key": "AIzaSyD9876543210zyxwvuTSrqponMLKJIHGF"'),
    ("systemd credpath",   "see /home/livings/.config/systemd/user-62bccda5420e4ef182cbfc4da3c9de06-"
                           "/run/user/1000/credentials/session-log.service"),
    ("bare machine-id",    "host id 62bccda5420e4ef182cbfc4da3c9de06 here"),
]

fails = 0
for name, text in CASES:
    out, hits = cap.redact(text)
    leaked = any(s in out for s in [
        "ghp_ABCdefGHIjklMNOpqrSTUvwx1234567890",
        "github_pat_11ABCDEFG",
        "sk-ant-api03-AbCdEfGhIjKlMnOpQrSt",
        "sk-proj-AbCdEfGhIjKlMnOpQrStUvWxYz0123",
        "AIzaSyD-1234567890abcdefghijklmnopqrstu",
        "AKIAIOSFODNN7EXAMPLE",
        "xoxb-123456789012",
        "abcdefghij0123456789ABCDEFGHIJK",
        "eyJhbGciOiJIUzI1NiJ9",
        "MIIEowIBAAKCAQEA1234",
        "superSecretBchRpcPass99",
        "aVeryLongPasswordValue12345",
    ])
    ok = (not leaked) and bool(hits)
    print(f"  {'PASS' if ok else 'FAIL'}  {name:22} -> {','.join(hits) or 'NO HITS'}")
    if not ok:
        fails += 1
        print(f"        got: {out[:100]}")

# A clean line must survive untouched.
clean = "check whether the BCH wallet still exists and what it holds"
out, hits = cap.redact(clean)
ok = out == clean and not hits
print(f"  {'PASS' if ok else 'FAIL'}  {'clean text unchanged':22} -> {out[:44]!r}")
if not ok:
    fails += 1

print(f"\n{len(CASES)+1 - fails}/{len(CASES)+1} passed")
sys.exit(1 if fails else 0)
