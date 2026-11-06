#!/usr/bin/env bash
# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
# handoff-to-opencode.sh
# Hermes -> OpenCode handoff: packages torch and invokes OpenCode
# Usage: handoff-to-opencode.sh <project> <repo_path> [prompt]
set -euo pipefail

PROJECT="${1:?Usage: $0 <project> <repo_path> [prompt]}"
REPO_PATH="${2:?Usage: $0 <project> <repo_path> [prompt]}"
PROMPT="${3:-Continue this codebase}"

TORCH_DIR="$HOME/.hermes/torches"
TORCH_PATH="$TORCH_DIR/$PROJECT"

if [ ! -d "$TORCH_PATH" ]; then
    echo "Error: No torch found for project: $PROJECT"
    echo "Create one with: torch create $PROJECT <files...>"
    exit 1
fi

echo "[handoff] Loading torch: $PROJECT"
echo "[handoff] Repo: $REPO_PATH"

# Copy torch files into repo
if [ -d "$TORCH_PATH/files" ]; then
    cp -r "$TORCH_PATH/files/"* "$REPO_PATH/" 2>/dev/null || true
    echo "[handoff] Files copied to repo"
fi

# Launch OpenCode with handoff context
cd "$REPO_PATH"
echo "[handoff] Starting OpenCode with prompt: $PROMPT"
opencode --prompt "$PROMPT"

echo "[handoff] OpenCode session ended"
echo "[handoff] Remember to: git add, commit, push"
