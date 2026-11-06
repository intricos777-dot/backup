# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
"""Sync neuromorphic node network to the Satalight/Cerebellum grid."""
from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

NEUROMORPHIC_NODES_PATH = Path("/home/livings/Projects/vm-bootstrap/specs/neuromorphic_nodes.json")


def load_neuromorphic_nodes() -> list[dict[str, Any]]:
    if not NEUROMORPHIC_NODES_PATH.exists():
        return []
    try:
        data = json.loads(NEUROMORPHIC_NODES_PATH.read_text(encoding="utf-8"))
        return data.get("nodes", [])
    except Exception:
        return []


def map_node_to_cerebellum(node: dict[str, Any]) -> dict[str, Any]:
    return {
        "node_id": node.get("name"),
        "satellite_id": node.get("vm"),
        "chain_id": "neuromorphic",
        "status": "online",
        "loaded_agents": [node.get("role", "general")],
        "last_heartbeat": datetime.now(timezone.utc).isoformat(),
        "actions": node.get("actions", []),
        "role": node.get("role"),
    }


def sync_all() -> list[dict[str, Any]]:
    return [map_node_to_cerebellum(n) for n in load_neuromorphic_nodes()]


def node_for_name(name: str) -> dict[str, Any] | None:
    for node in load_neuromorphic_nodes():
        if node.get("name") == name:
            return map_node_to_cerebellum(node)
    return None
