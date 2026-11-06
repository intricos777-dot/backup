#!/usr/bin/env python3
# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
"""
OpenCode Bridge (Secured)
=========================
Translates Hermes torches into OpenCode-compatible work sessions.

Security fixes:
- Path traversal prevention
- Input validation
- Safe file operations

Usage:
    opencode_bridge.py prepare <project> <repo_path>
"""

import sys
import json
import shutil
import re
import os
from pathlib import Path
from datetime import datetime, timezone

from torch import validate_project_name, TORCH_DIR, ALLOWED_FILENAME_CHARS

SESSION_TEMPLATE = """# OpenCode Session - {project}
## Torch: {torch_id}
## Started: {timestamp}

## Context
{description}

## Files Loaded
{files}

## Next Steps
{prompt}
"""

def prepare_session(project: str, repo_path: str) -> Path:
    """Prepare OpenCode session from torch."""
    project = validate_project_name(project)
    repo = Path(repo_path).resolve()
    
    if not repo.exists():
        raise FileNotFoundError(f"Repository not found: {repo_path}")
    if not repo.is_dir():
        raise ValueError(f"Repository path is not a directory: {repo_path}")
    
    torch_path = TORCH_DIR / project
    if not torch_path.exists():
        raise FileNotFoundError(f"No torch found for project: {project}")
    
    # Copy torch files to repo
    files_src = torch_path / "files"
    if not files_src.exists():
        raise FileNotFoundError(f"Torch files directory missing: {files_src}")
    
    copied_files = []
    for f in files_src.iterdir():
        # Validate filename
        if not ALLOWED_FILENAME_CHARS.match(f.name):
            print(f"[opencode-bridge] Skipping invalid filename: {f.name}")
            continue
        
        dst = repo / f.name
        if dst.exists():
            dst.unlink()
        shutil.copy2(f, dst)
        os.chmod(dst, 0o600)
        copied_files.append(f.name)
        print(f"[opencode-bridge] Loaded: {f.name}")
    
    # Read metadata
    metadata_file = torch_path / "torch.toml"
    handoff_file = torch_path / "handoff.md"
    
    description = ""
    if handoff_file.exists():
        lines = handoff_file.read_text().splitlines()
        for i, line in enumerate(lines):
            if line.startswith("## Description"):
                if i + 1 < len(lines):
                    description = lines[i + 1].strip()
                break
    
    torch_id = "unknown"
    if metadata_file.exists():
        for line in metadata_file.read_text().splitlines():
            if line.startswith("torch_id"):
                torch_id = line.split("=")[1].strip().strip('"')
                break
    
    session_content = SESSION_TEMPLATE.format(
        project=project,
        torch_id=torch_id,
        timestamp=datetime.now(timezone.utc).isoformat(),
        description=description,
        files="\n".join(f"- `{f}`" for f in copied_files),
        prompt="Continue from torch handoff"
    )
    
    session_file = repo / ".opencode_session.md"
    session_file.write_text(session_content)
    os.chmod(session_file, 0o600)
    print(f"[opencode-bridge] Session file: {session_file}")
    return session_file


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(1)
    
    command = sys.argv[1].lower()
    
    if command == "prepare":
        if len(sys.argv) < 4:
            print("Usage: opencode_bridge.py prepare <project> <repo_path>")
            sys.exit(1)
        try:
            prepare_session(sys.argv[2], sys.argv[3])
        except (ValueError, FileNotFoundError) as e:
            print(f"[opencode-bridge] ERROR: {e}")
            sys.exit(1)
    
    else:
        print(f"Unknown command: {command}")
        print(__doc__)
        sys.exit(1)


if __name__ == "__main__":
    main()