#!/usr/bin/env bash
# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
set -uo pipefail
REPO_DIR="/home/livings/github-intricos777/hermes-self-evolve"
REPO="hermes-self-evolve"
LOG="/home/livings/.hermes/logs/bde-self-heal.log"
mkdir -p "$(dirname "$LOG")"
cd "$REPO_DIR"
echo "[$(date '+%Y-%m-%d %H:%M:%S')] self-heal $REPO start" >> "$LOG"
[ -f COPYRIGHT.txt ] || echo "MISSING COPYRIGHT" >> "$LOG"
[ -f configs/bde-policy.json ] || echo "MISSING bde-policy" >> "$LOG"
[ -d src ] || echo "MISSING src dir" >> "$LOG"
[ -d "$HOME/.hermes-self-evolve" ] || echo "MISSING data dir" >> "$LOG"
echo "[$(date '+%Y-%m-%d %H:%M:%S')] self-heal $REPO end" >> "$LOG"
