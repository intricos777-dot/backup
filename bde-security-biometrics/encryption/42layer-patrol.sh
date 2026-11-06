#!/usr/bin/env bash
# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode, kilo) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode, kilo) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
#
# 42-Layer Encryption — PATROL / VERIFICATION
#
# Deployment check: performs a real 42-layer round-trip against the live
# secrets. Proves the deployment, not just the code. Fails if secrets are
# missing, unreadable, or mismatched.
#
# Usage:
#   42layer-patrol.sh          # run patrol once
#   42layer-patrol.sh --quiet  # only print PATROL OK/FAIL
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_DIR="$(dirname "$SCRIPT_DIR")"
CONF="$REPO_DIR/encryption/42layer.conf"
CONF_LOCAL="$REPO_DIR/encryption/42layer.conf.local"

if [ -f "$CONF_LOCAL" ]; then
  . "$CONF_LOCAL"
elif [ -f "$CONF" ]; then
  . "$CONF"
fi

QUIET="${1:-}"
QE_SECRET_FILE="${QE_SECRET_FILE:-$HOME/.config/quantum-enochian/secret}"
PUNCHCRYPT_ENV="${PUNCHCRYPT_ENV:-PUNCHCRYPT_PASSPHRASE}"
QE_CONTEXT="${QE_CONTEXT:-bde-42layer-system}"

if [ -z "$QUIET" ]; then
  echo "=== 42-Layer Patrol $(date -u +%Y-%m-%dT%H:%M:%SZ) ==="
fi

# --- Preconditions ---
ok=1
[ -f "$QE_SECRET_FILE" ] || { [ -z "$QUIET" ] && echo "FAIL: QE_SECRET_FILE missing: $QE_SECRET_FILE"; ok=0; }
[ -n "${!PUNCHCRYPT_ENV:-}" ] || { [ -z "$QUIET" ] && echo "FAIL: $PUNCHCRYPT_ENV not set"; ok=0; }

if [ "$ok" -eq 0 ]; then
  [ -z "$QUIET" ] && echo "=== PATROL FAILED: preconditions not met ==="
  exit 1
fi

# --- Round-trip ---
TMP_DIR=$(mktemp -d /tmp/42layer-patrol.XXXXXX)
trap 'rm -rf "$TMP_DIR"' EXIT

probe="42layer-patrol-$(date +%s%N)"
printf '%s' "$probe" > "$TMP_DIR/probe.txt"

if ! "$SCRIPT_DIR/42layer-seal.sh" --input-file "$TMP_DIR/probe.txt" --output "$TMP_DIR/sealed.42" >/dev/null 2>&1; then
  [ -z "$QUIET" ] && echo "FAIL: 42-layer seal"
  echo "PATROL FAILED"
  exit 1
fi

if ! "$SCRIPT_DIR/42layer-unseal.sh" --input "$TMP_DIR/sealed.42" --output "$TMP_DIR/unsealed.txt" >/dev/null 2>&1; then
  [ -z "$QUIET" ] && echo "FAIL: 42-layer unseal"
  echo "PATROL FAILED"
  exit 1
fi

recovered=$(cat "$TMP_DIR/unsealed.txt")
if [ "$recovered" != "$probe" ]; then
  [ -z "$QUIET" ] && echo "FAIL: round-trip mismatch"
  echo "PATROL FAILED"
  exit 1
fi

if [ -z "$QUIET" ]; then
  echo "OK: punchcrypt x$((QE_LAYERS + 1))-$((QE_LAYERS + PC_LAYERS)) (ChaCha20+HMAC-SHA256)"
  echo "OK: quantum-enochian x1-$QE_LAYERS (AES-256-GCM, 3 triads of 7)"
  echo "PATROL OK: $((QE_LAYERS + PC_LAYERS))-layer round-trip verified against live secrets"
else
  echo "PATROL OK"
fi
