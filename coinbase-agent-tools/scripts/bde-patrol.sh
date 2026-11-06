#!/usr/bin/env bash
# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
set -uo pipefail
REPO="$HOME/Projects/coinbase-agent-tools"
echo "=== BDE patrol $(date -u +%Y-%m-%dT%H:%M:%SZ) ==="
[ -f "$REPO/COPYRIGHT.txt" ] && echo "OK COPYRIGHT" || echo "FAIL COPYRIGHT"
[ -f "$REPO/src/cli.ts" ] && echo "OK src" || echo "FAIL src"
echo "=== patrol complete ==="
