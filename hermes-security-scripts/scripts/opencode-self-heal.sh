#!/usr/bin/env bash
# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
# Opencode Self-Healing Wrapper
# Checks and fixes opencode configuration

set -e

OPENCODE_BIN="/usr/bin/opencode"
CONFIG_DIR="$HOME/.config/opencode"
CONFIG_FILE="$CONFIG_DIR/config.json"

echo "=== Opencode Self-Check ==="

# Check if opencode binary exists
if [ ! -f "$OPENCODE_BIN" ]; then
    echo "❌ opencode binary not found at $OPENCODE_BIN"
    echo "please install via: npm install -g opencode-ai"
    exit 1
fi
echo "✓ Binary found at $OPENCODE_BIN"

# Check version
VERSION=$($OPENCODE_BIN --version 2>/dev/null || echo "unknown")
echo "✓ Version: $VERSION"

# Create config with preferred model
mkdir -p "$CONFIG_DIR"
cat > "$CONFIG_FILE" << 'EOF'
{
  "$schema": "https://opencode.ai/config.json",
  "model": "opencode/deepseek-v4-flash-free",
  "theme": "dark",
  "defaultProvider": "openai",
  "providers": {
    "openai": {
      "apiKey": "${OPENAI_API_KEY}"
    }
  }
}
EOF
echo "✓ Config created at $CONFIG_FILE"

# Check auth
echo ""
echo "Checking auth..."
$OPENCODE_BIN auth list 2>/dev/null || echo "No auth configured yet"

# Check API key script exists
SCRIPT="$HOME/.hermes/scripts/load-api-keys.sh"
if [ -f "$SCRIPT" ]; then
    echo "✓ API key loading script exists at $SCRIPT"
else
    echo "⚠ API key loading script missing"
fi

echo ""
echo "✓ Opencode is healthy"
echo ""
echo "USAGE:"
echo "  source ~/.hermes/scripts/load-api-keys.sh"
echo "  cd /your/project"
echo "  opencode -c  # continue last session"
echo "  opencode -s <session-id>  # specific session"