#!/usr/bin/env bash
# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
set -uo pipefail
REPO="$HOME/Projects/coinbase-agent-tools"
LOG="$HOME/.hermes/logs/bde-self-heal.log"
mkdir -p "$(dirname "$LOG")"
echo "[$(date '+%Y-%m-%d %H:%M:%S')] self-heal coinbase-agent-tools start" >> "$LOG"
[ -f "$REPO/package.json" ] || echo "MISSING package.json" >> "$LOG"
[ -f "$REPO/src/cli.ts" ] || echo "MISSING cli" >> "$LOG"
echo "[$(date '+%Y-%m-%d %H:%M:%S')] self-heal coinbase-agent-tools end" >> "$LOG"
