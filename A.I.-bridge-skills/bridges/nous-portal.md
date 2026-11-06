<!-- Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work -->
# Nous Portal

| Field | Value |
| --- | --- |
| Bridge target AI | Nous / Hermes / Lia |
| Description | Shared Nous Portal inference token used by Hermes and lia-void-workspace. |
| Status | blocked |

Expected token file: `~/.hermes/shared/nous_auth.json` (0600). It is absent, so the doctor reports `MISSING` and remote model calls cannot be made. Requires an interactive `hermes login` / `hermes portal` flow; it cannot be generated locally.
