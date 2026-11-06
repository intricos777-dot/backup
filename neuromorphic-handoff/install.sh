#!/usr/bin/env bash
# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
# Point ~/.hermes/scripts/torch at this repo's torch.py.
#
# The deployed path is a symlink, not a copy, so the repo stays the single
# source of truth. A previous copy drifted until the committed file and the
# deployed file were two different implementations.
set -euo pipefail

REPO_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
SOURCE="$REPO_DIR/torch.py"
TARGET="${1:-$HOME/.hermes/scripts/torch}"

[ -f "$SOURCE" ] || { echo "error: $SOURCE not found" >&2; exit 1; }

chmod 755 "$SOURCE"
mkdir -p "$(dirname "$TARGET")"

if [ -e "$TARGET" ] && [ ! -L "$TARGET" ]; then
    backup="${TARGET}.bak-$(date +%Y%m%d%H%M%S)"
    echo "note: $TARGET is a regular file, not a symlink"
    echo "      backing it up to $backup before replacing"
    mv "$TARGET" "$backup"
fi

ln -sfn "$SOURCE" "$TARGET"
echo "linked $TARGET -> $SOURCE"

"$TARGET" list >/dev/null && echo "verified: torch list runs"
