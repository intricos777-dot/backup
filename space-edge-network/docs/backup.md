<!-- Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work -->
# Encrypted Satellite Backups

- Backup chunks are AES-GCM encrypted before storage
- Each chunk is tagged to a satellite id and stored under a per-satellite directory
- Metadata is tracked via `POST /v1/backups`
- Key material comes from `SEN_ENCRYPTION_KEY` or is generated per-store
