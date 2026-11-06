<!-- Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work -->
# Living Sin Search

Local-first answer engine. Indexes your repos/docs/notes, answers via local LLM, optional web fallback.

## Features
- Local repo/doc indexer
- Local-first generation via Ollama
- Optional web search fallback
- System CLI + optional daemon
- Encrypted local state, no telemetry
- Hardened: no outside code paths from closed-source services

## Modules
- `core/index` — file/repo indexing
- `core/retrieval` — search/rerank
- `core/generation` — LLM orchestration
- `core/web` — optional web search
- `cli` — terminal interface
- `deploy` — systemd/user service
- `tests` — unittest suite
- `docs` — usage, privacy, model config

## Status
Private. Scaffold.
