#!/bin/bash
# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
# Self-debug wrapper for market-library
set -uo pipefail
LOG="logs/debug-latest.log"
mkdir -p "$(dirname "$LOG")"
ts() { date '+%Y-%m-%d %H:%M:%S'; }

echo "[$(ts)] self-debug start" >> "$LOG"

python3 -m unittest tests.test_integration 2>&1 | tee -a "$LOG"
RESULT=${PIPESTATUS[0]}

if [ "$RESULT" -ne 0 ]; then
  echo "[$(ts)] FAIL tests exit=$RESULT" >> "$LOG"
else
  echo "[$(ts)] PASS tests" >> "$LOG"
fi

echo "[$(ts)] self-debug end" >> "$LOG"
