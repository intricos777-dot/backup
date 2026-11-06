#!/usr/bin/env bash
# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
# lss-query-wrapper.sh — reads trigger file, runs lss.py, cleans up
set -euo pipefail

QUERY_FILE="${LSS_QUERY_FILE:-$HOME/.local/share/lss-query.txt}"
mkdir -p "$(dirname "$QUERY_FILE")"

if [[ ! -s "$QUERY_FILE" ]]; then
    echo "[lss-wrapper] ERROR: empty or missing query file: $QUERY_FILE" >&2
    exit 1
fi

# First line = query, rest = optional scan paths
QUERY="$(head -1 "$QUERY_FILE")"
SCAN="$(tail -n +2 "$QUERY_FILE" | tr '\n' ' ' | sed 's/  */ /g' | sed 's/^ //;s/ $//')"

# Clean up trigger file
rm -f "$QUERY_FILE"

# Build lss.py args
ARGS=()
if [[ -n "$SCAN" ]]; then
    ARGS+=(--scan $SCAN)
fi
ARGS+=(--query "$QUERY")

echo "[lss-wrapper] running: lss.py ${ARGS[*]}" >&2
exec /usr/bin/python3 /home/livings/Projects/living-sin-search/cli/lss.py "${ARGS[@]}"
