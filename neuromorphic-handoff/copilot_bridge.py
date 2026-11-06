#!/usr/bin/env python3
# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
"""
GitHub Copilot Handoff Bridge (Secured)
========================================
Converts a torch into commands Copilot can execute for git storage.

Security fixes:
- Input validation
- Path traversal prevention
- Safe output formatting

Usage:
    copilot_bridge.py <project> [repo_url] [branch]
"""

import sys
import re
from pathlib import Path

from torch import validate_project_name, TORCH_DIR

REPO_URL_PATTERN = re.compile(r'^https?://[a-zA-Z0-9./\-_]+$')
BRANCH_PATTERN = re.compile(r'^[a-zA-Z0-9_\-./]+$')


def validate_repo_url(url: str) -> str:
    if not REPO_URL_PATTERN.match(url):
        raise ValueError(f"Invalid repository URL: {url}")
    return url


def validate_branch(branch: str) -> str:
    if not BRANCH_PATTERN.match(branch):
        raise ValueError(f"Invalid branch name: {branch}")
    return branch


def main():
    if len(sys.argv) < 2:
        print("Usage: copilot_bridge.py <project> [repo_url] [branch]")
        print("  repo_url defaults to https://github.com/user/repo.git")
        print("  branch defaults to main")
        sys.exit(1)
    
    try:
        project = validate_project_name(sys.argv[1])
        repo_url = validate_repo_url(sys.argv[2] if len(sys.argv) > 2 else "https://github.com/user/repo.git")
        branch = validate_branch(sys.argv[3] if len(sys.argv) > 3 else "main")
    except ValueError as e:
        print(f"Error: {e}")
        sys.exit(1)
    
    torch_path = TORCH_DIR / project
    if not torch_path.exists():
        print(f"Error: No torch found for project: {project}")
        sys.exit(1)
    
    # Read metadata
    metadata = {}
    metadata_file = torch_path / "torch.toml"
    if metadata_file.exists():
        for line in metadata_file.read_text().splitlines():
            if "=" in line and not line.startswith("#"):
                key, val = line.split("=", 1)
                metadata[key.strip()] = val.strip().strip('"')
    
    torch_id = metadata.get("torch_id", "unknown")
    
    # Safe escape for shell output
    safe_project = project.replace('`', '\\`').replace('$', '\\$')
    safe_torch_id = torch_id.replace('`', '\\`').replace('$', '\\$')
    safe_repo_url = repo_url.replace('`', '\\`').replace('$', '\\$')
    safe_branch = branch.replace('`', '\\`').replace('$', '\\$')
    safe_desc = metadata.get('description', 'N/A').replace('`', '\\`').replace('$', '\\$')
    safe_created = metadata.get('created_at', 'unknown')
    safe_agents = str(metadata.get('agents', '[]')).replace('`', '\\`').replace('$', '\\$')
    safe_file_count = metadata.get('file_count', '0')
    
    print(f"""# GitHub Copilot Handoff: {safe_project}
## Torch ID: {safe_torch_id}

## Steps for Copilot

1. **Clone the repository**
   ```bash
   git clone {safe_repo_url} /tmp/handoff-{safe_project}
   cd /tmp/handoff-{safe_project}
   git checkout {safe_branch}
   ```

2. **Apply torch files**
   Copy these files from `~/.hermes/torches/{safe_project}/files/` into the repo:
""")
    
    files_dir = torch_path / "files"
    if files_dir.exists():
        for f in sorted(files_dir.iterdir()):
            # Validate filename before output
            if re.match(r'^[a-zA-Z0-9_.\-]+$', f.name):
                print(f"   - `{f.name}`")
    
    print(f"""
3. **Commit changes**
   ```bash
   git add -A
   git commit -m "feat: handoff torch {safe_torch_id} - {safe_project}"
   ```

4. **Push**
   ```bash
   git push origin {safe_branch}
   ```

## Torch Details
- **Project:** {safe_project}
- **Torch ID:** {safe_torch_id}
- **Description:** {safe_desc}
- **Files:** {safe_file_count}
- **Created:** {safe_created}

## Agent Chain
{safe_agents}
""")


if __name__ == "__main__":
    main()