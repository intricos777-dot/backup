<!-- Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work -->
# living-sin-models

Cloud-save + node-sync layer for Living Sin AI models.

**Principle:** model *weights* are never committed to git. Only the
**manifest** (name, license, blob digest, where it's stored) lives here.
The actual blobs live on your self-hosted storage node (`MODEL_STORE`).

## Files
- `MANIFEST.json` — model registry (node, storage type, per-model license/blob/stored_at).
- `save-model.sh` — export a local Ollama model's blob to `MODEL_STORE`, update manifest.
- `pull-model.sh` — restore a model from `MODEL_STORE` into local Ollama.
- `lia-sync.py` — register this node's models + storage endpoint with the Lia bridge (4123) so other nodes know what exists and where it can be pulled *legally* (@intricos777-dot).

## Usage
```
export MODEL_STORE=s3://living-sin-models      # or ssh://user@vps:/models or /mnt/nas/models
./save-model.sh qwen3.6:latest
./lia-sync.py
# on another node:
export MODEL_STORE=s3://living-sin-models
./pull-model.sh qwen3.6:latest
```

## "Satellites / relays we can legally use"
Lia coordinates *which storage/relay endpoints are operable* per node. The
legal boundary is yours to set: a self-hosted VPS, NAS, or S3 bucket you
control is fine. Literal RF satellites (ham OSCAR, Starlink, Inmarsat)
require their own licensing/hardware and are out of scope here — Lia only
tracks the endpoints you authorize in `MANIFEST.json` / `MODEL_STORE`.
