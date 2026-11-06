<!-- Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work -->
# Cerebellum Node Network

Distributed AI agent runtime across the satellite chain.

## Concepts
- Agent packages are versioned bundles with manifest + files
- Satellite nodes run `NodeRuntime` and load local agents
- Replication propagates agents across chain nodes
- Mesh discovery finds nearby nodes by `chain_id`

## APIs
- `GET /v1/cerebellum` — list nodes
- `POST /v1/cerebellum` — register node
- `POST /v1/cerebellum/agents` — publish agent package
- `GET /v1/cerebellum/agents/{agent_id}` — retrieve agent manifest

## Security
- Agent signatures: SHA256 manifest checksum
- Permissions declared in manifest
- Local node policy gates execution
