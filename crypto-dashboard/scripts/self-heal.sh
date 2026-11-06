#!/usr/bin/env bash
# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
set -uo pipefail
REPO="$HOME/Projects/crypto-dashboard"
LOG="$HOME/.hermes/logs/bde-self-heal.log"
mkdir -p "$(dirname "$LOG")"
echo "[$(date '+%Y-%m-%d %H:%M:%S')] self-heal crypto-dashboard start" >> "$LOG"
[ -f "$REPO/COPYRIGHT.txt" ] || echo "MISSING COPYRIGHT" >> "$LOG"
[ -f "$REPO/configs/bde-policy.json" ] || echo "MISSING bde-policy" >> "$LOG"
[ -d "$REPO/scripts" ] || echo "MISSING scripts dir" >> "$LOG"
echo "[$(date '+%Y-%m-%d %H:%M:%S')] self-heal crypto-dashboard end" >> "$LOG"
