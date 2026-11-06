#!/usr/bin/env bash
# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
# pull-model.sh — restore a model from your self-hosted storage node
# (MODEL_STORE) back into local Ollama, using the recorded blob.
#
# Usage:  MODEL_STORE=s3://bucket/models ./pull-model.sh qwen3.6:latest
set -euo pipefail
MODEL="${1:?usage: pull-model.sh <model:tag>}"
STORE="${MODEL_STORE:?set MODEL_STORE (ssh:// / s3:// / /local/path)}"
HERE="$(cd "$(dirname "$0")" && pwd)"

echo "== pull-model: $MODEL <- $STORE =="

BLOB=$(python3 - "$MODEL" <<'PY'
import sys, json, os
m = sys.argv[1]
p = os.path.join(os.path.dirname(__file__), "MANIFEST.json")
d = json.load(open(p))
for e in d["models"]:
    if e["name"] == m:
        print(e.get("blob","")); break
PY
)
[ -z "$BLOB" ] && { echo "Model $MODEL not in manifest / no blob recorded"; exit 1; }
echo "blob: $BLOB"

# fetch blob from storage node
mkdir -p "$HOME/.ollama/models/blobs"
case "$STORE" in
  ssh://*)  scp -r "$STORE/blobs/$BLOB" "$HOME/.ollama/models/blobs/" ;;
  s3://*)   aws s3 cp "$STORE/blobs/$BLOB" "$HOME/.ollama/models/blobs/$BLOB" ;;
  *)        cp -r "$STORE/blobs/$BLOB" "$HOME/.ollama/models/blobs/" ;;
esac

# recreate the Ollama model from the blob (modelfile references the digest)
ollama create "$MODEL" -f <(echo "FROM $BLOB") 2>/dev/null || ollama pull "$MODEL"
echo "== $MODEL restored locally. =="
