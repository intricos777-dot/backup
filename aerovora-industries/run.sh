#!/usr/bin/env bash
# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
set -eo pipefail

DIR="$(cd "$(dirname "$0")" && pwd)"
cd "$DIR"

# Load .env if present
if [ -f "$DIR/.env" ]; then
  set -a; source "$DIR/.env"; set +a
fi

# Activate venv
source "$DIR/venv/bin/activate"

# Ensure DB directory exists
mkdir -p "$DIR/data"

export AEROVORA_BASE_URL="${AEROVORA_BASE_URL:-http://0.0.0.0:8777}"
export AEROVORA_SITE_URL="${AEROVORA_SITE_URL:-https://intricos777-dot.github.io/aerovora-storefront}"

exec uvicorn backend.main:app --host 0.0.0.0 --port 8777 --reload
