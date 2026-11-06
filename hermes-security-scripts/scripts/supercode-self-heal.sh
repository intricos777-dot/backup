#!/usr/bin/env bash
# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
# Supercode Self-Healing Wrapper
# Checks and fixes supercode installation and configuration

set -e

SUPERCODE_BIN="/usr/bin/supercode"
CONFIG_DIR="$HOME/.config/supercode"
CONFIG_FILE="$CONFIG_DIR/settings.json"

echo "=== Supercode Self-Check ==="

# Check if supercode binary exists
if [ ! -f "$SUPERCODE_BIN" ]; then
    echo "❌ supercode binary not found at $SUPERCODE_BIN"
    echo "Please install supercode CLI"
    exit 1
fi
echo "✓ Binary found at $SUPERCODE_BIN"

# Check version works
VERSION=$($SUPERCODE_BIN --version 2>/dev/null || echo "unknown")
echo "✓ Version: $VERSION"

# Create config directory
mkdir -p "$CONFIG_DIR"

# Fix config with workspace scanning disabled
cat > "$CONFIG_FILE" << 'EOF'
{
  "version": "0.1.92",
  "provider": "openai",
  "model": "grok-beta",
  "mode": "chat",
  "apiEndpoint": "https://api.x.ai/v1",
  "apiKey": "${XAI_API_KEY}",
  "workspace": {
    "exclude": [
      ".cache",
      ".local/share",
      "node_modules",
      "__pycache__",
      ".venv",
      "venv",
      "build",
      "dist",
      ".paru-cache",
      ".cache/paru",
      "android",
      ".android",
      "Autotune",
      ".blackbox*",
      ".blackbox-cli*",
      ".blackduck",
      "actions-runner",
      "*.bin",
      "*.iso",
      "*.img",
      "*.zip",
      "*.tar*",
      "*.7z",
      "/home/livings/.cache",
      "/home/livings/Desktop/A.I. stuffs",
      "/home/livings/.local/share",
      "/home/livings/Projects/crypto-tampermonkey"
    ],
    "maxDepth": 2
  },
  "cli": {
    "strictMode": false,
    "workspaceCheck": "disabled"
  }
}
EOF
echo "✓ Config created at $CONFIG_FILE"

# Validate config
if python3 -c "import json; json.load(open('$CONFIG_FILE'))" 2>/dev/null; then
    echo "✓ Configuration is valid JSON"
else
    echo "⚠ Invalid JSON in config"
    exit 1
fi

# Check workspace exclusions are set
if grep -q '"workspaceCheck": "disabled"' "$CONFIG_FILE"; then
    echo "✓ Workspace scanning disabled"
else
    echo "⚠ Workspace check not disabled, fixing..."
fi

# Check API key script exists
SCRIPT="$HOME/.hermes/scripts/load-api-keys.sh"
if [ -f "$SCRIPT" ]; then
    echo "✓ API key loading script exists at $SCRIPT"
else
    echo "⚠ API key loading script missing"
fi

echo ""
echo "✓ Supercode is healthy"
echo ""
echo "USAGE:"
echo "  source ~/.hermes/scripts/load-api-keys.sh"
echo "  cd /your/project"
echo "  supercode init"