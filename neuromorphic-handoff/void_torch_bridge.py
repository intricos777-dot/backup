#!/usr/bin/env python3
# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
"""
void_torch_bridge.py — Connect Void workspace editor to the torch neuromorphic handoff system.

Reads files from the Void workspace via the void-bridge HTTP API and creates torches.
Deploys torches back into the Void workspace.

Usage:
    void-torch create <torch_name> <files...> [--description "desc"]
    void-torch deploy <torch_name> [--path <workspace_path>]
    void-torch status <torch_name>
    void-torch list
    void-torch sync <torch_name> <files...>
    void-torch read <workspace_path>
    void-torch write <workspace_path> <content>
    void-torch search <pattern> [--path <path>] [--glob <glob>]
    void-torch tree [--path <path>] [--depth <depth>]

Environment:
    VOID_BRIDGE_TOKEN  — void-bridge bearer token (required)
    VOID_BRIDGE_HOST   — default 127.0.0.1
    VOID_BRIDGE_PORT   — default 8787
    VOID_BRIDGE_ROOT   — default ~/Projects
"""

import sys
import os
import json
import argparse
import urllib.request
import urllib.error
import urllib.parse
from pathlib import Path

# Add the neuromorphic-handoff repo to path for torch imports
sys.path.insert(0, str(Path(__file__).parent))
from torch import NeuromorphicTorch, deploy_torch, list_torches, get_torch_status

# ------------------------------------------------------------------ config

HOST = os.environ.get("VOID_BRIDGE_HOST", "127.0.0.1")
PORT = int(os.environ.get("VOID_BRIDGE_PORT", "8787"))
ROOT = os.environ.get("VOID_BRIDGE_ROOT", str(Path.home() / "Projects"))

TOKEN_FILE = Path.home() / ".hermes" / "torches" / ".void_bridge_token"


def resolve_token():
    """Resolve the void-bridge bearer token, or raise if unavailable.

    Kept as a function (not module-level sys.exit) so this module can be
    imported by the MCP server without killing the host process.
    """
    token = os.environ.get("VOID_BRIDGE_TOKEN")
    if not token and TOKEN_FILE.exists():
        token = TOKEN_FILE.read_text().strip()
    if not token:
        raise RuntimeError(
            "VOID_BRIDGE_TOKEN not set and no token file at "
            f"{TOKEN_FILE}. Read it from the running void-bridge process "
            "and write it there (0600)."
        )
    return token


BASE_URL = f"http://{HOST}:{PORT}"


# ------------------------------------------------------------------ HTTP helpers

def _request(method, path, body=None):
    """Make an HTTP request to void-bridge."""
    url = f"{BASE_URL}{path}"
    data = json.dumps(body).encode() if body else None
    req = urllib.request.Request(url, data=data, method=method)
    req.add_header("Authorization", f"Bearer {resolve_token()}")
    req.add_header("Content-Type", "application/json")
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            return json.loads(resp.read().decode())
    except urllib.error.HTTPError as e:
        error_body = e.read().decode() if e.fp else ""
        raise RuntimeError(f"void-bridge returned {e.code}: {error_body}")
    except urllib.error.URLError as e:
        raise RuntimeError(f"cannot connect to void-bridge at {BASE_URL}: {e}")


def v_read(path):
    """Read a file from the Void workspace."""
    return _request("GET", f"/read?path={urllib.parse.quote(path)}")


def v_write(path, content):
    """Write a file to the Void workspace."""
    return _request("POST", "/write", {"path": path, "content": content})


def v_search(pattern, path=".", glob="*", limit=50):
    """Search files in the Void workspace."""
    return _request("POST", "/search", {
        "pattern": pattern, "path": path, "glob": glob, "limit": limit
    })


def v_tree(path=".", depth=2):
    """List the workspace tree."""
    return _request("GET", f"/tree?path={urllib.parse.quote(path)}&depth={depth}")


def v_health():
    """Check void-bridge health."""
    return _request("GET", "/health")


# ------------------------------------------------------------------ torch operations

def _log(msg):
    """Diagnostics go to stderr — stdout is the JSON-RPC channel for MCP."""
    print(msg, file=sys.stderr)


def torch_create(name, files, description=""):
    """Create a torch from files in the Void workspace. Returns the torch."""
    torch = NeuromorphicTorch(name)

    # Read each file from void-bridge and write to a temp location
    # Use a temp dir so torch sees clean filenames (no prefix leakage)
    import tempfile
    temp_dir = Path(tempfile.mkdtemp(prefix="void_torch_"))
    temp_files = []
    try:
        for f in files:
            result = v_read(f)
            content = result.get("content", "")
            temp_path = temp_dir / Path(f).name
            temp_path.write_text(content)
            temp_files.append(str(temp_path))

        torch.create(temp_files, description)
    finally:
        # Cleanup temp dir
        import shutil
        shutil.rmtree(temp_dir, ignore_errors=True)

    _log(f"Created torch: {name} (id: {torch.torch_id})")
    _log(f"  Files: {torch.file_count}")
    _log(f"  Agents: {', '.join(torch.agents) if torch.agents else '(none)'}")
    return torch


def torch_deploy(name, path=None):
    """Deploy a torch back into the Void workspace. Returns the deployed paths."""
    torch = NeuromorphicTorch.load(name)

    if not torch.files_dir.exists():
        raise FileNotFoundError(f"Torch {name} has no files to deploy")

    deployed = []
    for f in torch.files_dir.iterdir():
        content = f.read_text()
        # Deploy to the specified path or root
        target = f"{path}/{f.name}" if path else f.name
        v_write(target, content)
        deployed.append(target)

    _log(f"Deployed torch: {name} (id: {torch.torch_id})")
    _log(f"  Files deployed: {len(deployed)}")
    for d in deployed:
        _log(f"    -> {d}")
    return deployed


def torch_status(name):
    """Return torch status as a dict."""
    return get_torch_status(name)


def torch_list():
    """Return every torch's status."""
    return list_torches()


def torch_sync(name, files):
    """Sync files from Void workspace to an existing torch. Returns the torch."""
    torch = NeuromorphicTorch.load(name)

    import tempfile
    import shutil
    temp_dir = Path(tempfile.mkdtemp(prefix="void_torch_"))
    try:
        for f in files:
            result = v_read(f)
            content = result.get("content", "")
            temp_path = temp_dir / Path(f).name
            temp_path.write_text(content)
            torch.add_file(str(temp_path))
            _log(f"  Added: {f}")
    finally:
        shutil.rmtree(temp_dir, ignore_errors=True)

    _log(f"Synced torch: {name} (files: {torch.file_count})")
    return torch


# ------------------------------------------------------------------ CLI

def main():
    parser = argparse.ArgumentParser(
        description="Connect Void workspace editor to the torch neuromorphic handoff system",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    sub = parser.add_subparsers(dest="command", help="Command to run")
    
    # create
    p_create = sub.add_parser("create", help="Create a torch from Void workspace files")
    p_create.add_argument("name", help="Torch/project name")
    p_create.add_argument("files", nargs="+", help="Files to include (workspace-relative paths)")
    p_create.add_argument("--description", "-d", default="", help="Torch description")
    
    # deploy
    p_deploy = sub.add_parser("deploy", help="Deploy a torch back into the Void workspace")
    p_deploy.add_argument("name", help="Torch name")
    p_deploy.add_argument("--path", "-p", default=None, help="Target path in workspace")
    
    # status
    p_status = sub.add_parser("status", help="Show torch status")
    p_status.add_argument("name", help="Torch name")
    
    # list
    sub.add_parser("list", help="List all torches")
    
    # sync
    p_sync = sub.add_parser("sync", help="Sync files from Void workspace to existing torch")
    p_sync.add_argument("name", help="Torch name")
    p_sync.add_argument("files", nargs="+", help="Files to sync")
    
    # read
    p_read = sub.add_parser("read", help="Read a file from the Void workspace")
    p_read.add_argument("path", help="File path (workspace-relative)")
    
    # write
    p_write = sub.add_parser("write", help="Write a file to the Void workspace")
    p_write.add_argument("path", help="File path (workspace-relative)")
    p_write.add_argument("content", help="File content")
    
    # search
    p_search = sub.add_parser("search", help="Search files in the Void workspace")
    p_search.add_argument("pattern", help="Regex pattern")
    p_search.add_argument("--path", "-p", default=".", help="Search path")
    p_search.add_argument("--glob", "-g", default="*", help="File glob")
    
    # tree
    p_tree = sub.add_parser("tree", help="List workspace tree")
    p_tree.add_argument("--path", "-p", default=".", help="Root path")
    p_tree.add_argument("--depth", "-d", type=int, default=2, help="Depth")
    
    args = parser.parse_args()
    
    if not args.command:
        parser.print_help()
        sys.exit(1)
    
    try:
        if args.command == "create":
            torch_create(args.name, args.files, args.description)

        elif args.command == "deploy":
            torch_deploy(args.name, args.path)

        elif args.command == "status":
            status = torch_status(args.name)
            print(f"Torch: {status['project']}")
            print(f"  ID:          {status['torch_id']}")
            print(f"  Description: {status['description'] or '(none)'}")
            print(f"  Created:     {status['created_at']}")
            print(f"  Files:       {status['file_count']}")
            print(f"  Agents:      {', '.join(status['agents']) if status['agents'] else '(none)'}")
            print(f"  Direction:   {status['direction']}")
            if status['files']:
                print("  File list:")
                for f in status['files']:
                    print(f"    - {f}")

        elif args.command == "list":
            torches = torch_list()
            if not torches:
                print("No torches found.")
            else:
                print(f"{'Torch':<30} {'ID':<18} {'Files':>5} {'Agents':<20} {'Direction':<10}")
                print("-" * 90)
                for t in torches:
                    agents = ', '.join(t['agents']) if t['agents'] else '-'
                    print(f"{t['project']:<30} {t['torch_id']:<18} {t['file_count']:>5} {agents:<20} {t['direction']:<10}")

        elif args.command == "sync":
            torch_sync(args.name, args.files)

        elif args.command == "read":
            result = v_read(args.path)
            print(result.get("content", ""))

        elif args.command == "write":
            result = v_write(args.path, args.content)
            print(f"Written: {result.get('written', args.path)}")

        elif args.command == "search":
            result = v_search(args.pattern, args.path, args.glob)
            matches = result.get("matches", [])
            print(f"Found {result.get('count', 0)} matches:")
            for m in matches:
                print(f"  {m}")

        elif args.command == "tree":
            result = v_tree(args.path, args.depth)
            print(json.dumps(result, indent=2))

    except Exception as e:
        print(f"ERROR: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
