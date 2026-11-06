#!/bin/bash
# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
# Blood Build — install script
# Restores all blood theme configs to their proper locations

set -e

REPO_DIR="$(cd "$(dirname "$0")/.." && pwd)"
BACKUP_DIR="$HOME/.local/share/blood-build-backup/$(date +%Y%m%d_%H%M%S)"

echo "Installing Blood Build..."
echo "Backing up existing configs to $BACKUP_DIR"

mkdir -p "$BACKUP_DIR"

# Alacritty
mkdir -p "$HOME/.config/alacritty"
if [ -f "$HOME/.config/alacritty/alacritty.toml" ]; then
    cp "$HOME/.config/alacritty/alacritty.toml" "$BACKUP_DIR/"
fi
cp "$REPO_DIR/alacritty/alacritty.toml" "$HOME/.config/alacritty/alacritty.toml"
echo "  [✓] Alacritty"

# Konsole
mkdir -p "$HOME/.local/share/konsole"
if [ -f "$HOME/.local/share/konsole/BlackRed.colorscheme" ]; then
    cp "$HOME/.local/share/konsole/BlackRed.colorscheme" "$BACKUP_DIR/"
fi
if [ -f "$HOME/.local/share/konsole/Garuda.profile" ]; then
    cp "$HOME/.local/share/konsole/Garuda.profile" "$BACKUP_DIR/"
fi
cp "$REPO_DIR/konsole/BlackRed.colorscheme" "$HOME/.local/share/konsole/"
cp "$REPO_DIR/konsole/Garuda.profile" "$HOME/.local/share/konsole/"
cp "$REPO_DIR/konsole/konsolerc" "$HOME/.config/konsolerc"
echo "  [✓] Konsole"

# OpenCode
mkdir -p "$HOME/.config/opencode/themes"
if [ -f "$HOME/.config/opencode/themes/voidlit.json" ]; then
    cp "$HOME/.config/opencode/themes/voidlit.json" "$BACKUP_DIR/"
fi
cp "$REPO_DIR/opencode/voidlit.json" "$HOME/.config/opencode/themes/voidlit.json"

# Also install to theme/ (opencode's documented lookup path) and activate it.
# Without the "theme" key in opencode.jsonc the file is inert.
mkdir -p "$HOME/.config/opencode/theme"
cp "$REPO_DIR/opencode/voidlit.json" "$HOME/.config/opencode/theme/voidlit.json"

OC_CONFIG="$HOME/.config/opencode/opencode.jsonc"
if [ -f "$OC_CONFIG" ]; then
    cp "$OC_CONFIG" "$BACKUP_DIR/opencode.jsonc" 2>/dev/null || true
    # Rewrite via python so we can never emit malformed JSON (sed on jsonc is fragile:
    # it mangles URLs, misses commas, and breaks on trailing comments).
    python3 - "$OC_CONFIG" << 'PYEOF' 2>/dev/null || echo "  [!] could not auto-set theme; set \"theme\": \"voidlit\" manually"
import json, re, sys

def strip_comments(src):
    """Remove // and /* */ comments, skipping string literals so URLs survive."""
    out, i, n = [], 0, len(src)
    while i < n:
        c = src[i]
        if c == '"':
            out.append(c); i += 1
            while i < n:                      # copy string verbatim, honouring escapes
                out.append(src[i])
                if src[i] == '\\':
                    i += 1
                    if i < n: out.append(src[i])
                elif src[i] == '"':
                    i += 1
                    break
                i += 1
            continue
        if src.startswith('//', i):
            while i < n and src[i] != '\n': i += 1
            continue
        if src.startswith('/*', i):
            end = src.find('*/', i + 2)
            i = n if end == -1 else end + 2
            continue
        out.append(c); i += 1
    return ''.join(out)

p = sys.argv[1]
try:
    cfg = json.loads(strip_comments(open(p).read()))
except Exception:
    sys.exit(1)
cfg['theme'] = 'voidlit'
open(p, 'w').write(json.dumps(cfg, indent=2) + '\n')
PYEOF
fi
echo "  [✓] OpenCode (voidlit installed + activated)"

# Hermes
mkdir -p "$HOME/.hermes/skins"
if [ -f "$HOME/.hermes/skins/blood.yaml" ]; then
    cp "$HOME/.hermes/skins/blood.yaml" "$BACKUP_DIR/"
fi
cp "$REPO_DIR/themes/blood.yaml" "$HOME/.hermes/skins/blood.yaml"
echo "  [✓] Hermes"

# GTK
if [ -f "$HOME/.config/gtk-3.0/settings.ini" ]; then
    cp "$HOME/.config/gtk-3.0/settings.ini" "$BACKUP_DIR/gtk3-settings.ini"
fi
if [ -f "$HOME/.config/gtk-4.0/settings.ini" ]; then
    cp "$HOME/.config/gtk-4.0/settings.ini" "$BACKUP_DIR/gtk4-settings.ini"
fi
cp "$REPO_DIR/gtk/settings.ini" "$HOME/.config/gtk-3.0/settings.ini"
cp "$REPO_DIR/gtk/settings.ini" "$HOME/.config/gtk-4.0/settings.ini"
if [ -f "$HOME/.gtkrc-2.0" ]; then
    cp "$HOME/.gtkrc-2.0" "$BACKUP_DIR/gtkrc-2.0"
fi
cp "$REPO_DIR/gtk/.gtkrc-2.0" "$HOME/.gtkrc-2.0"
echo "  [✓] GTK"

# Fonts
mkdir -p "$HOME/.local/share/fonts"
cp "$REPO_DIR/fonts/DancingScript-VariableFont_wght.ttf" "$HOME/.local/share/fonts/"
cp "$REPO_DIR/fonts/GreatVibes-Regular.ttf" "$HOME/.local/share/fonts/"
mkdir -p "$HOME/.config/fontconfig/conf.d"
cp "$REPO_DIR/fontconfig/99-greatvibes-bold.conf" "$HOME/.config/fontconfig/conf.d/"
fc-cache -f
echo "  [✓] Fonts"

# Icon theme (Blood inherits BeautyLine,hicolor; repo ships no icon artwork)
mkdir -p "$HOME/.local/share/icons/Blood"
cp "$REPO_DIR/icons/Blood/index.theme" "$HOME/.local/share/icons/Blood/"
echo "  [✓] Blood icon theme"

# KDE globals
# Great Vibes is deliberately NOT applied as the global UI font by default.
# Buildlog records a lockout on this machine whose prime suspect was Great
# Vibes reaching the lock screen and dialogs: it is a calligraphy face with a
# single Regular weight (no bold, no italic), and synthetic emboldening does
# not give it the glyph coverage a UI font needs. It stays available for
# terminal/editor use, where it is legible and deliberate.
#
# To re-enable, set BLOOD_GLOBAL_FONT=1 before running this script.
if [ "${BLOOD_GLOBAL_FONT:-0}" = "1" ]; then
    kwriteconfig6 --file kdeglobals --group General --key font "Great Vibes,16,-1,5,75,0,0,0,0,0" 2>/dev/null
    kwriteconfig6 --file kdeglobals --group General --key fixed "Great Vibes,16,-1,5,4,75,0,0,0,0,0" 2>/dev/null
    echo "  [✓] KDE Plasma (Great Vibes global font APPLIED — lockout risk)"
else
    echo "  [~] KDE Plasma: icon theme only, global UI font left untouched"
    echo "      (BLOOD_GLOBAL_FONT=1 to re-enable Great Vibes globally)"
fi
# Icon theme is cosmetic and safe to keep applying.
kwriteconfig6 --file kdeglobals --group Icons --key Theme Blood 2>/dev/null
echo "  [✓] KDE Plasma"

# Rebuild system cache
kbuildsycoca6 --noincremental 2>/dev/null || true
echo "  [✓] System cache"

echo ""
echo "Blood Build installed. Log out and back in to see all changes."
echo "Backup saved to: $BACKUP_DIR"
