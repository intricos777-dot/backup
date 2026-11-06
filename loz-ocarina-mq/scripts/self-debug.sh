#!/bin/bash
# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
# Self-debug wrapper
set -uo pipefail
LOG="logs/debug-latest.log"
mkdir -p "$(dirname "$LOG")"
ts() { date '+%Y-%m-%d %H:%M:%S'; }
echo "[$(ts)] self-debug start" >> "$LOG"
echo "[$(ts)] CMake scaffold check" >> "$LOG"
if [ -f "CMakeLists.txt" ]; then
  echo "[$(ts)] PASS CMakeLists.txt present" >> "$LOG"
else
  echo "[$(ts)] FAIL CMakeLists.txt missing" >> "$LOG"
fi
echo "[$(ts)] self-debug end" >> "$LOG"
