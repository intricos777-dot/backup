#!/bin/bash
# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
# Load secrets from .env (git-ignored) before starting
if [ -f .env ]; then
  set -a
  source .env
  set +a
fi
SCRIPT_DIR=$(cd "$(dirname "$0")" && pwd)
exec node --require ./node_modules/tsx/dist/preflight.cjs --import file://"$SCRIPT_DIR"/node_modules/tsx/dist/loader.mjs src/index.ts
