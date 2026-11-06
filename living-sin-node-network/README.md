<!-- Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode, Glyph Cluster) - collaborative work -->
# Living Sin Node Network

Offline-first peer mesh for hosting and orchestrating agent workloads. Designed to keep services online, queue work while offline, and sync state when peers reconnect.

## Nodes
- `orchestrator`: accepts/dispatches tasks, coordinates fleet
- `worker`: claims and executes tasks
- `relay`: forwards messages/state between segments

## Quick start
```bash
# Node A (orchestrator)
LIA_NODE_NAME=ls-orch-1 LIA_NODE_ROLE=orchestrator LIA_NODE_PORT=4137 lia node-start

# Node B (worker) peers to A
LIA_NODE_NAME=ls-worker-1 LIA_NODE_ROLE=worker LIA_NODE_PORT=4138 LIA_NODE_PEERS=127.0.0.1:4137 lia node-start
```

## Integration
Uses `lia-cli` offline node network module (`src/offline-node-network.ts`).
