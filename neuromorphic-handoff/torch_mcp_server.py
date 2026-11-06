#!/usr/bin/env python3
# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
"""
torch_mcp_server.py — MCP surface for the neuromorphic handoff system.

Exposes torch operations AND the Void workspace (via void-bridge) as MCP tools,
so Void editor and Hermes can both reach the handoff pipeline as first-class
tools instead of shelling out to the CLI.

Run (stdio transport):
    python3 torch_mcp_server.py

Configure in Void (~/.void-editor/mcp.json) or Hermes (hermes mcp add).

Environment:
    VOID_BRIDGE_TOKEN  — void-bridge bearer token; falls back to the token file
    VOID_BRIDGE_HOST   — default 127.0.0.1
    VOID_BRIDGE_PORT   — default 8787
    TORCH_DIR          — default ~/.hermes/torches
"""

import json
import sys
from pathlib import Path

# Make the repo's torch.py and void_torch_bridge.py importable.
# NOTE: inserting this dir FIRST means `import torch` resolves to the local
# handoff module, not PyTorch. That is intentional and required.
sys.path.insert(0, str(Path(__file__).parent))

from mcp.server import MCPServer

import torch as T
import void_torch_bridge as V

mcp = MCPServer(name="torch-handoff")


def _safe(fn):
    """Run a tool body, returning a JSON error payload instead of raising.

    An uncaught exception becomes UnexpectedToolError, which tears down the
    JSON-RPC response stream for the whole session. Tools must always answer.
    """
    try:
        return fn()
    except Exception as e:
        return json.dumps({"error": f"{type(e).__name__}: {e}"}, indent=2)


# ------------------------------------------------------------------ torch tools

@mcp.tool()
def torch_list() -> str:
    """List every torch in the handoff store with id, file count and agents."""
    return _safe(lambda: json.dumps(T.list_torches(), indent=2))


@mcp.tool()
def torch_status(project: str) -> str:
    """Show one torch: id, description, files, agent chain, direction."""
    return _safe(lambda: json.dumps(T.get_torch_status(project), indent=2))


@mcp.tool()
def torch_create(project: str, files: list[str], description: str = "") -> str:
    """Create a torch from Void workspace files.

    `files` are workspace-relative paths (e.g. 'lia-void-workspace/README.md'),
    read through void-bridge.
    """
    def _run():
        t = V.torch_create(project, files, description)
        return json.dumps(t.get_status(), indent=2)
    return _safe(_run)


@mcp.tool()
def torch_deploy(project: str, path: str = "") -> str:
    """Deploy a torch's files into the Void workspace.

    `path` is the target directory inside the workspace; empty means the
    workspace root.
    """
    def _run():
        deployed = V.torch_deploy(project, path or None)
        return json.dumps({"project": project, "deployed": deployed}, indent=2)
    return _safe(_run)


@mcp.tool()
def torch_sync(project: str, files: list[str]) -> str:
    """Add Void workspace files to an existing torch."""
    def _run():
        t = V.torch_sync(project, files)
        return json.dumps(t.get_status(), indent=2)
    return _safe(_run)


@mcp.tool()
def torch_add_agent(project: str, agent: str) -> str:
    """Record an agent in a torch's handoff chain (audit trail)."""
    def _run():
        t = T.NeuromorphicTorch.load(project)
        t.add_agent(agent)
        return json.dumps(t.get_status(), indent=2)
    return _safe(_run)


@mcp.tool()
def torch_set_direction(project: str, direction: str) -> str:
    """Set handoff direction: 'outbound' or 'inbound'."""
    def _run():
        t = T.NeuromorphicTorch.load(project)
        t.set_direction(direction)
        return json.dumps(t.get_status(), indent=2)
    return _safe(_run)


@mcp.tool()
def torch_pack(project: str) -> str:
    """Pack a torch into a tar.gz archive for transport."""
    def _run():
        path = T.pack_torch(project)
        return json.dumps({"project": project, "archive": path}, indent=2)
    return _safe(_run)


# ------------------------------------------------------------------ void tools

@mcp.tool()
def void_read(path: str) -> str:
    """Read a file from the Void workspace via void-bridge."""
    return _safe(lambda: json.dumps(V.v_read(path), indent=2))


@mcp.tool()
def void_write(path: str, content: str) -> str:
    """Write a file into the Void workspace via void-bridge."""
    return _safe(lambda: json.dumps(V.v_write(path, content), indent=2))


@mcp.tool()
def void_search(pattern: str, path: str = ".", glob: str = "*", limit: int = 50) -> str:
    """Regex search the Void workspace (ripgrep, stdlib fallback)."""
    return _safe(lambda: json.dumps(V.v_search(pattern, path, glob, limit), indent=2))


@mcp.tool()
def void_tree(path: str = ".", depth: int = 2) -> str:
    """List the Void workspace tree under a path."""
    return _safe(lambda: json.dumps(V.v_tree(path, depth), indent=2))


@mcp.tool()
def void_health() -> str:
    """Check that void-bridge is reachable and report its root."""
    return _safe(lambda: json.dumps(V.v_health(), indent=2))


if __name__ == "__main__":
    mcp.run(transport="stdio")
