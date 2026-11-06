<!-- Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work -->
# Void Bridge

| Field | Value |
| --- | --- |
| Bridge target AI | Lia / local agents |
| Description | Local control surface for the Projects tree, listening on `127.0.0.1:8787` with bearer auth. |
| Status | working |

Repository: `/home/sin/Projects/void-bridge` (`.venv` + `run.sh`). Token: `~/.config/void-bridge.env` and `~/.hermes/torches/.void_bridge_token`. Health `GET /health` returns `{"ok": true, "root": "/home/sin/Projects"}`.
