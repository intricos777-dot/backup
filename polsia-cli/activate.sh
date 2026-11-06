#!/usr/bin/env bash
# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot)
# Activate Polsia CLI environment
POLSIA_DIR="$(cd "$(dirname "$0")" && pwd)"
export PATH="$POLSIA_DIR/venv/bin:$PATH"
export POLSIA_CONFIG_DIR="$HOME/.config/polsia"
export POLSIA_DATA_DIR="$HOME/.local/share/polsia"
echo "Polsia activated — run 'polsia --help' to get started."
exec "$SHELL"
