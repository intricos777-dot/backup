#!/usr/bin/env bash
# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode, Glyph Cluster) - collaborative work
set -euo pipefail
export LIA_NODE_NAME=${LIA_NODE_NAME:-ls-orch-local}
export LIA_NODE_ROLE=${LIA_NODE_ROLE:-orchestrator}
export LIA_NODE_PORT=${LIA_NODE_PORT:-4137}
exec lia node-start
