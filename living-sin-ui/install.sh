#!/usr/bin/env bash
# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
# Living Sin UI — installer for compatible Linux systems.
# Applies merch themes to Void/supercode, opencode, Konsole, and fish.
set -euo pipefail
SRC="$(cd "$(dirname "$0")" && pwd)"
HOME_DIR="${HOME:-/root}"

echo "== Living Sin UI installer =="

# --- Void / supercode themes ---
VOID_THEMES="$HOME_DIR/.config/Void/themes"
mkdir -p "$VOID_THEMES"
cp -n "$SRC/themes/"*.color-theme.json "$VOID_THEMES/" 2>/dev/null || true
echo "  Void themes -> $VOID_THEMES"

# --- opencode themes ---
OC_DIR="$HOME_DIR/.config/opencode/themes"
mkdir -p "$OC_DIR"
cp -n "$SRC/console/opencode/"*.json "$OC_DIR/" 2>/dev/null || true
mkdir -p "$HOME_DIR/.config/opencode"
[ -f "$HOME_DIR/.config/opencode/opencode.jsonc" ] || \
  printf '{\n  "$schema": "https://opencode.ai/config.json",\n  "theme": "voidlit"\n}\n' > "$HOME_DIR/.config/opencode/opencode.jsonc"
echo "  opencode themes -> $OC_DIR"

# --- Konsole colorschemes ---
KON_DIR="$HOME_DIR/.local/share/konsole"
mkdir -p "$KON_DIR"
cp -n "$SRC/console/konsole/"*.colorscheme "$KON_DIR/" 2>/dev/null || true
echo "  Konsole schemes -> $KON_DIR"

# --- fish yin-yang greeting ---
FISH_DIR="$HOME_DIR/.config/fish"
mkdir -p "$FISH_DIR"
cp -n "$SRC/assets/shell/fish/config.fish" "$FISH_DIR/config.fish" 2>/dev/null || true
echo "  fish config -> $FISH_DIR/config.fish"

# --- emblems (optional, for wallpapers / login managers) ---
EMB="$HOME_DIR/.local/share/living-sin/emblems"
mkdir -p "$EMB"
cp -n "$SRC/assets/emblems/"*.svg "$SRC/assets/emblems/"*.png "$EMB/" 2>/dev/null || true
echo "  emblems -> $EMB"

echo "== Done. Restart Void/Konsole/fish to load. Select theme: Living Sin <theme>. =="
