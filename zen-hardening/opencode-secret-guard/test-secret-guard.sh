#!/usr/bin/env bash
# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
#
# test-secret-guard.sh — regression tests for the redaction patterns and scrubber.
# No real secrets are used. The JS runtime is not available here, so the
# pattern set is mirrored in Python and the plugin source is checked for the
# same rule names/hooks.
#
set -euo pipefail

REPO="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PLUGIN="$REPO/secret-guard.js"

bash -n "$REPO/install.sh"
python3 -m py_compile "$REPO/scrub-opencode-db.py"

python3 - "$PLUGIN" <<'PY'
import re
import sys
from pathlib import Path

plugin = Path(sys.argv[1])
source = plugin.read_text(encoding="utf-8")

required = [
    "github-fine-grained",
    "github-classic",
    "anthropic",
    "openai",
    "slack",
    "aws-access-key",
    "google-api-key",
    "private-key",
    "bearer-token",
    "assigned-secret",
    "tool.execute.before",
    "tool.execute.after",
    "experimental.text.complete",
    "permission.ask",
    "OPENCODE_SECRET_GUARD",
]
missing = [name for name in required if name not in source]
assert not missing, f"plugin missing: {missing}"

RULES = [
    ("private-key", re.compile(r"-----BEGIN [A-Z0-9 ]*PRIVATE KEY-----[\s\S]{0,20000}?-----END [A-Z0-9 ]*PRIVATE KEY-----")),
    ("github-fine-grained", re.compile(r"github_pat_[A-Za-z0-9_]{22,255}")),
    ("github-classic", re.compile(r"gh[pousr]_[A-Za-z0-9]{36,}")),
    ("anthropic", re.compile(r"sk-ant-[A-Za-z0-9_-]{20,}")),
    ("openai", re.compile(r"sk-(?:proj-)?[A-Za-z0-9_-]{20,}")),
    ("slack", re.compile(r"xox[baprs]-[A-Za-z0-9-]{10,}")),
    ("aws-access-key", re.compile(r"(?:AKIA|ASIA)[0-9A-Z]{16}")),
    ("google-api-key", re.compile(r"AIza[0-9A-Za-z_-]{35}")),
]

ASSIGNED = re.compile(r"""(["']?(?:api[_-]?key|access[_-]?token|auth[_-]?token|secret|password|passwd|pwd|token)["']?\s*[:=]\s*["']?)([A-Za-z0-9_\-.\/+=]{16,})""", re.I)
BEARER = re.compile(r"(Authorization\s*:\s*Bearer\s+)\S+", re.I)

def redact(text):
    hits = []
    for name, rx in RULES:
        text, n = rx.subn(f"[REDACTED:{name}]", text)
        hits += [name] * n
    text, n = BEARER.subn(r"\1[REDACTED:bearer-token]", text)
    hits += ["bearer-token"] * n
    text, n = ASSIGNED.subn(r"\1[REDACTED:secret-value]", text)
    hits += ["assigned-secret"] * n
    return text, hits

secret = "ghp_" + "A" * 36
fine = "github_pat_" + "B" * 30
key_block = "-----BEGIN OPENSSH PRIVATE KEY-----\nAAAA\n-----END OPENSSH PRIVATE KEY-----"
cases = [
    (secret, "github-classic"),
    (fine, "github-fine-grained"),
    ("sk-ant-" + "C" * 24, "anthropic"),
    ("sk-proj-" + "D" * 24, "openai"),
    ("xoxb-" + "1" * 12, "slack"),
    ("AKIA" + "E" * 16, "aws-access-key"),
    ("AIza" + "F" * 35, "google-api-key"),
    (key_block, "private-key"),
    ("Authorization: Bearer abc.def.ghi", "bearer-token"),
    ('password = "Sup3rS3cretValue12345"', "assigned-secret"),
]
for text, expected in cases:
    out, hits = redact(text)
    assert "[REDACTED:" in out and expected in hits, (expected, hits, out)
    assert text not in out

benign = [
    "the token bucket refilled",
    "ghp_ is a prefix, not a token",
    "commit deadbeefcafebabe",
    "tokenizer.py handles text",
    "Authorization: Basic dXNlcjpwYXNz",
]
for text in benign:
    out, hits = redact(text)
    assert out == text and not hits, (text, out, hits)

SECRET_PATH = re.compile(
    r"""(?:^|[\/\s"'=:@])(?:tokens?[^\/\s"'=:]*\.txt|tokens?\.txt|\.env(?:\.[^\/\s"'=]+)?|id_(?:rsa|ed25519|ecdsa|dsa)(?:\.pub)?|[^\/\s"'=:]+\.(?:pem|key|p12|pfx|jks|keystore)|\.git-credentials|\.netrc|\.npmrc|\.pypirc|credentials?\.(?:json|ya?ml|txt)|secrets?\.(?:json|ya?ml|conf|cfg|txt)|tokens?\.(?:json|ya?ml|conf|cfg))(?=$|[\s"'\/])""",
    re.I,
)
blocked = [
    "~/Desktop/token.txt",
    "/home/u/.env",
    "id_ed25519",
    "server.pem",
    "secrets.conf",
    "credentials.json",
    ".git-credentials",
]
allowed = [
    "tokenizer.py",
    "secret-watch.sh",
    "test-secret-guard.sh",
    "src/token_bucket.py",
    "README.md",
]
for text in blocked:
    assert SECRET_PATH.search(text), text
for text in allowed:
    assert not SECRET_PATH.search(text), text

print("plugin patterns: PASS")
PY

TMP="$(mktemp -d)"
trap 'rm -rf "$TMP"' EXIT

python3 - "$TMP" <<'PY'
import sqlite3
import sys
from pathlib import Path

root = Path(sys.argv[1])
secret = "ghp_" + "A" * 36
prefix = secret[:11]
(root / "state").mkdir()
(root / "state" / "session.log").write_text(f"tool output contained {secret}\n", encoding="utf-8")
(root / "needles").write_text(secret + "\n", encoding="utf-8")
db = sqlite3.connect(root / "opencode.db")
db.execute("CREATE TABLE messages (id INTEGER PRIMARY KEY, text TEXT, note TEXT)")
db.execute("INSERT INTO messages (text, note) VALUES (?, ?)", (f"leak {secret} and {prefix}", "clean"))
db.commit()
db.close()
PY

python3 "$REPO/scrub-opencode-db.py" \
  --db "$TMP/opencode.db" --dir "$TMP/state" \
  --needle-file "$TMP/needles" --prefixes 11 --force > "$TMP/dry.out"
grep -q "DRY-RUN" "$TMP/dry.out"

python3 "$REPO/scrub-opencode-db.py" \
  --db "$TMP/opencode.db" --dir "$TMP/state" \
  --needle-file "$TMP/needles" --prefixes 11 --apply --force > "$TMP/apply.out"
grep -q "remaining after apply: database 0 value(s), files 0 match(es)" "$TMP/apply.out"

python3 - "$TMP" <<'PY'
import sqlite3
import sys
from pathlib import Path

root = Path(sys.argv[1])
secret = "ghp_" + "A" * 36
prefix = secret[:11]
db = sqlite3.connect(root / "opencode.db")
rows = [r[0] for r in db.execute("SELECT text FROM messages")]
db.close()
assert all(secret not in r and prefix not in r for r in rows), rows
assert all("[REDACTED]" in r for r in rows), rows
log = (root / "state" / "session.log").read_text(encoding="utf-8")
assert secret not in log and prefix not in log, log
print("scrubber: PASS")
PY

echo "all secret-guard tests: PASS"
