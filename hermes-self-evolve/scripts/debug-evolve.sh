#!/usr/bin/env bash
# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
set -uo pipefail
REPO="$HOME/Projects/hermes-self-evolve"
LOG="$HOME/.hermes/logs/bde-self-debug.log"
mkdir -p "$(dirname "$LOG")"
echo "[$(date '+%Y-%m-%d %H:%M:%S')] self-debug hermes-self-evolve start" >> "$LOG"
echo "=== repo state ===" >> "$LOG"
ls -la "$REPO" >> "$LOG" 2>&1 || true
echo "=== git status ===" >> "$LOG"
git -C "$REPO" status --short >> "$LOG" 2>&1 || true
echo "=== evolver memory ===" >> "$LOG"
cat "$HOME/.hermes-self-evolve/memory.json" 2>/dev/null >> "$LOG" || echo "no memory yet" >> "$LOG"
echo "[$(date '+%Y-%m-%d %H:%M:%S')] self-debug hermes-self-evolve end" >> "$LOG"
