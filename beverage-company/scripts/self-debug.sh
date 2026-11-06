#!/usr/bin/env bash
# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
set -uo pipefail
LOG="/home/livings/.hermes/logs/bde-self-debug.log"
mkdir -p "$(dirname "$LOG")"
echo "[$(date '+%Y-%m-%d %H:%M:%S')] self-debug $repo start" >> "$LOG"
echo "[$(date '+%Y-%m-%d %H:%M:%S')] self-debug $repo end" >> "$LOG"
