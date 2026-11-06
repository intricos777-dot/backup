#!/usr/bin/env bash
# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
set -euo pipefail
DIR="$(cd "$(dirname "$0")" && pwd)"
cd "$DIR"
if [ -f "$DIR/.env" ]; then
  set -a; source "$DIR/.env"; set +a
fi
source "$DIR/venv/bin/activate"
mkdir -p "$DIR/data"
export POLSIA_GLOBAL_TRADE_CONFIG="${POLSIA_GLOBAL_TRADE_CONFIG:-$DIR/config/default.yaml}"
exec uvicorn backend.main:app --host 127.0.0.1 --port 8778
