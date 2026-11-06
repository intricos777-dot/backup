# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
import json
import subprocess
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


def run_bash(command: str, timeout: int = 60) -> dict:
    try:
        result = subprocess.run(
            ["bash", "-c", command],
            capture_output=True,
            text=True,
            timeout=timeout,
        )
        return {
            "success": result.returncode == 0,
            "stdout": result.stdout.strip(),
            "stderr": result.stderr.strip(),
            "exit_code": result.returncode,
        }
    except subprocess.TimeoutExpired:
        return {"success": False, "stdout": "", "stderr": "Command timed out", "exit_code": -1}
    except FileNotFoundError as e:
        return {"success": False, "stdout": "", "stderr": str(e), "exit_code": -1}


def read_file(path: str) -> str:
    p = Path(path).expanduser().resolve()
    if not p.exists():
        return f"File not found: {path}"
    return p.read_text()


def write_file(path: str, content: str):
    p = Path(path).expanduser().resolve()
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(content)
    return f"Written to {path}"


def list_files(pattern: str = "*") -> list[str]:
    import glob as g
    return g.glob(pattern)


def web_search(query: str) -> str:
    try:
        result = subprocess.run(
            ["curl", "-s", f"https://api.duckduckgo.com/?q={query}&format=json"],
            capture_output=True,
            text=True,
            timeout=15,
        )
        data = json.loads(result.stdout)
        return json.dumps(data.get("AbstractText", "No results"), indent=2)
    except Exception as e:
        return f"Search failed: {e}"


def web_fetch(url: str) -> str:
    try:
        result = subprocess.run(
            ["curl", "-sL", url],
            capture_output=True,
            text=True,
            timeout=30,
        )
        return result.stdout[:5000] if result.returncode == 0 else f"Failed: {result.stderr}"
    except Exception as e:
        return f"Fetch failed: {e}"


TOOL_REGISTRY: dict[str, Any] = {
    "run_bash": run_bash,
    "read_file": read_file,
    "write_file": write_file,
    "list_files": list_files,
    "web_search": web_search,
    "web_fetch": web_fetch,
}


TOOL_DEFINITIONS = [
    {
        "name": "run_bash",
        "description": "Run a bash command",
        "parameters": {"command": "string"},
    },
    {
        "name": "read_file",
        "description": "Read a file from disk",
        "parameters": {"path": "string"},
    },
    {
        "name": "write_file",
        "description": "Write content to a file",
        "parameters": {"path": "string", "content": "string"},
    },
    {
        "name": "web_search",
        "description": "Search the web",
        "parameters": {"query": "string"},
    },
    {
        "name": "web_fetch",
        "description": "Fetch a URL",
        "parameters": {"url": "string"},
    },
]
