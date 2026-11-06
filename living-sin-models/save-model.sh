#!/usr/bin/env bash
# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
# save-model.sh — export a local Ollama model's blob to your self-hosted
# storage node (MODEL_STORE), then record it in MANIFEST.json.
#
# Usage:  MODEL_STORE=s3://bucket/models ./save-model.sh qwen3.6:latest
# MODEL_STORE examples:
#   ssh://user@vps:/srv/models
#   s3://living-sin-models
#   /mnt/nas/models            (local mount)
#
# The model WEIGHTS go to MODEL_STORE (never to git). Only the manifest
# (name/license/blob-ref/stored_at) is committed to this repo.
set -euo pipefail

MODEL="${1:?usage: save-model.sh <model:tag>}"
STORE="${MODEL_STORE:?set MODEL_STORE (ssh:// / s3:// / /local/path)}"
HERE="$(cd "$(dirname "$0")" && pwd)"

echo "== save-model: $MODEL -> $STORE =="

# 1) ensure model is local in Ollama
if ! curl -s --max-time 5 "http://localhost:11434/api/show" -d "{\"model\":\"$MODEL\"}" >/dev/null 2>&1; then
  echo "Model $MODEL not found locally in Ollama. Pulling..."
  ollama pull "$MODEL"
fi

# 2) get the blob digest from Ollama's manifest
MANIFEST_JSON=$(curl -s --max-time 10 "http://localhost:11434/api/show" -d "{\"model\":\"$MODEL\"}")
BLOB=$(printf '%s' "$MANIFEST_JSON" | grep -oE 'sha256:[a-f0-9]{64}' | head -1)
[ -z "$BLOB" ] && { echo "Could not resolve blob digest for $MODEL"; exit 1; }
echo "blob: $BLOB"

# 3) copy the blob to the storage node
case "$STORE" in
  ssh://*)  ssh_target="${STORE#ssh://}"; ssh "${ssh_target%%:*}" "mkdir -p ${ssh_target#*:}" ; scp -r "$HOME/.ollama/models/blobs/$BLOB" "$STORE/blobs/" ;;
  s3://*)   aws s3 cp "$HOME/.ollama/models/blobs/$BLOB" "$STORE/blobs/$BLOB" ;;
  *)        mkdir -p "$STORE/blobs"; cp -r "$HOME/.ollama/models/blobs/$BLOB" "$STORE/blobs/" ;;
esac
echo "copied blob to $STORE/blobs/$BLOB"

# 4) record in manifest
python3 - "$MODEL" "$BLOB" "$STORE" <<'PY'
import sys, json, os
m, blob, store = sys.argv[1], sys.argv[2], sys.argv[3]
p = os.path.join(os.path.dirname(__file__), "MANIFEST.json")
d = json.load(open(p))
found = False
for e in d["models"]:
    if e["name"] == m:
        e["blob"] = blob
        e["stored_at"] = f"{store}/blobs/{blob}"
        e["size_bytes"] = os.path.getsize(os.path.expanduser(f"~/.ollama/models/blobs/{blob}")) if os.path.exists(os.path.expanduser(f"~/.ollama/models/blobs/{blob}")) else e.get("size_bytes",0)
        found = True
if not found:
    d["models"].append({"name": m, "license": "UNKNOWN", "source": "", "size_bytes": 0, "blob": blob, "stored_at": f"{store}/blobs/{blob}", "legal_note": ""})
json.dump(d, open(p, "w"), indent=2)
print("manifest updated for", m)
PY

echo "== done. Commit MANIFEST.json (NOT the weights) and push. =="
