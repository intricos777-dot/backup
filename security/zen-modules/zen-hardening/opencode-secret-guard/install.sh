#!/usr/bin/env bash
# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
#
# install.sh — install the opencode secret guard into ~/.config/opencode.
# Non-destructive: backs up existing plugin/AGENTS.md before writing.
#
set -euo pipefail

REPO="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
CONFIG_DIR="${XDG_CONFIG_HOME:-$HOME/.config}/opencode"
PLUGIN_DIR="$CONFIG_DIR/plugin"
PLUGIN_DST="$PLUGIN_DIR/secret-guard.js"
AGENTS_DST="$CONFIG_DIR/AGENTS.md"
STAMP="$(date +%Y%m%d_%H%M%S)"
BACKUP="$CONFIG_DIR/.secret-guard-backup/$STAMP"

for f in "$REPO/secret-guard.js" "$REPO/AGENTS.md" "$REPO/test-secret-guard.sh"; do
  [[ -f "$f" ]] || { echo "error: missing $f" >&2; exit 1; }
done

mkdir -p "$PLUGIN_DIR" "$BACKUP"

if [[ -f "$PLUGIN_DST" ]]; then
  cp -a -- "$PLUGIN_DST" "$BACKUP/secret-guard.js"
fi
cp -a -- "$REPO/secret-guard.js" "$PLUGIN_DST"
chmod 644 "$PLUGIN_DST"
echo "installed plugin: $PLUGIN_DST"

if [[ ! -f "$AGENTS_DST" ]]; then
  cp -a -- "$REPO/AGENTS.md" "$AGENTS_DST"
  echo "installed agent rules: $AGENTS_DST"
elif grep -qF '<!-- BEGIN opencode-secret-guard -->' "$AGENTS_DST"; then
  echo "agent rules already present: $AGENTS_DST"
else
  cp -a -- "$AGENTS_DST" "$BACKUP/AGENTS.md"
  {
    printf '\n'
    cat -- "$REPO/AGENTS.md"
  } >> "$AGENTS_DST"
  echo "appended agent rules: $AGENTS_DST (backup: $BACKUP/AGENTS.md)"
fi

"$REPO/test-secret-guard.sh"

echo
echo "Guard installed. Quit and restart opencode for it to load."
echo "Temporary bypass: OPENCODE_SECRET_GUARD=off opencode"
