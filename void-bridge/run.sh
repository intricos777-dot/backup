#!/usr/bin/env bash
# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
# Start the void-bridge HTTP control surface.
#
# Token resolution order — the token file is the durable source of truth so the
# server and its consumers (torch MCP tools, void-torch CLI) never disagree:
#   1. VOID_BRIDGE_TOKEN from the environment (systemd EnvironmentFile)
#   2. $TOKEN_FILE, if it already exists
#   3. generate one and persist it to $TOKEN_FILE (0600)
# Falling straight through to a fresh random token stranded every consumer with
# a 401, so step 3 writes the token down instead of discarding it.
set -e
cd "$(dirname "$0")"
[ -d .venv ] || python3 -m venv .venv
# shellcheck disable=SC1091
. .venv/bin/activate
pip install -q -r requirements.txt 2>/dev/null || true

TOKEN_FILE="${VOID_BRIDGE_TOKEN_FILE:-$HOME/.hermes/torches/.void_bridge_token}"

if [ -z "${VOID_BRIDGE_TOKEN:-}" ] && [ -s "$TOKEN_FILE" ]; then
    VOID_BRIDGE_TOKEN="$(tr -d '[:space:]' < "$TOKEN_FILE")"
fi

if [ -z "${VOID_BRIDGE_TOKEN:-}" ]; then
    VOID_BRIDGE_TOKEN="$(openssl rand -hex 24)"
    mkdir -p "$(dirname "$TOKEN_FILE")"
    (umask 077; printf '%s' "$VOID_BRIDGE_TOKEN" > "$TOKEN_FILE")
    echo "generated a new token and wrote it to $TOKEN_FILE"
fi

# Keep the token file in step with whatever token we actually run with.
if [ -s "$TOKEN_FILE" ] && [ "$(tr -d '[:space:]' < "$TOKEN_FILE")" != "$VOID_BRIDGE_TOKEN" ]; then
    (umask 077; printf '%s' "$VOID_BRIDGE_TOKEN" > "$TOKEN_FILE")
    echo "updated $TOKEN_FILE to match the running token"
fi

export VOID_BRIDGE_TOKEN
export VOID_BRIDGE_ROOT="${VOID_BRIDGE_ROOT:-$HOME/Projects}"
echo "void-bridge token resolved; consumers read it from $TOKEN_FILE"
exec python3 bridge.py
