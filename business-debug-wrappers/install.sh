#!/bin/bash
# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
# Install business-debug-wrappers

set -e

INSTALL_DIR="$HOME/.local/bin"
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

echo "Installing business-debug-wrappers..."

# Create install directory
mkdir -p "$INSTALL_DIR"

# Create wrapper script.
# Path resolved from this script's own location; was hardcoded to
# $HOME/Projects/security/business-debug-wrappers, which does not exist
# on this machine and made the wrapper fail on first run.
cat > "$INSTALL_DIR/business-debug" << EOF
#!/bin/bash
exec python3 "$SCRIPT_DIR/debug_wrapper.py" "\$@"
EOF

chmod +x "$INSTALL_DIR/business-debug"

# Create config directory
mkdir -p "$HOME/.config/debug-wrapper"
mkdir -p "$HOME/.local/share/debug-wrapper/logs"
mkdir -p "$HOME/.local/share/debug-wrapper/reports"

echo "✅ business-debug installed to $INSTALL_DIR/business-debug"
echo ""
echo "Commands:"
echo "  business-debug --all                          # Check everything"
echo "  business-debug --repo ~/Projects/games/x      # Check specific repo"
echo "  business-debug --logs                         # Analyze recent logs"
echo "  business-debug --fix                          # Fix detected issues"
echo "  business-debug --performance                  # Performance analysis"
echo "  business-debug --security                     # Security audit"
echo "  business-debug --dependencies                 # Dependency analysis"
echo "  business-debug --config                       # Config validation"
echo "  business-debug --api                          # API endpoint testing"
echo ""
echo "Run your first scan:"
echo "  business-debug --all"
