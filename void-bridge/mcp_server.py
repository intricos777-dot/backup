#!/usr/bin/env python3
# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
"""
void-bridge MCP server (mcp SDK 2.0). Wraps the exact same functional API the
HTTP bridge exposes, so Hermes (or any MCP client) gets file + git + remote
tools with identical path confinement and auth assumptions.

Run:  python3 mcp_server.py        (stdio transport; for Void / MCP clients)
The HTTP bridge (bridge.py) can run alongside or independently.
"""
import os
import json

from mcp.server import MCPServer

import bridge as B  # reuse the confined functional API

mcp = MCPServer(name="void-bridge")


@mcp.tool()
def read_file(path: str) -> str:
    """Read a text file under the Void workspace root."""
    return json.dumps(B.b_read(path))


@mcp.tool()
def search(pattern: str, path: str = ".", glob: str = "*", limit: int = 50) -> str:
    """Regex search files in the workspace (ripgrep, stdlib fallback)."""
    return json.dumps(B.b_search(pattern, path, glob, limit))


@mcp.tool()
def tree(path: str = ".", depth: int = 2) -> str:
    """List the workspace tree under a path."""
    return json.dumps(B.b_tree(path, depth))


@mcp.tool()
def write_file(path: str, content: str) -> str:
    """Write/create a file under the workspace root."""
    return json.dumps(B.b_write(path, content))


@mcp.tool()
def reset(path: str, mode: str = "backup") -> str:
    """Reset a file: 'backup' copies to .voidbak, 'git' restores from HEAD."""
    return json.dumps(B.b_reset(path, mode))


@mcp.tool()
def git_status(repo: str) -> str:
    """git status --porcelain -b for a repo under the workspace."""
    return json.dumps(B.b_git_status(repo))


@mcp.tool()
def git_commit(repo: str, message: str, all_files: bool = False) -> str:
    """Commit changes in a workspace repo."""
    return json.dumps(B.b_git_commit(repo, message, all_files))


@mcp.tool()
def git_push(repo: str) -> str:
    """Push a workspace repo to its origin."""
    return json.dumps(B.b_git_push(repo))


@mcp.tool()
def git_pull(repo: str) -> str:
    """Pull (fast-forward only) a workspace repo from origin."""
    return json.dumps(B.b_git_pull(repo))


@mcp.tool()
def remotes() -> str:
    """List every workspace repo with its git remotes + ahead count."""
    return json.dumps(B.b_remotes())


if __name__ == "__main__":
    mcp.run(transport="stdio")
