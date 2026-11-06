#!/usr/bin/env python3
# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
"""
Neuromorphic Handoff Runner (Secured)
======================================
One-command handoff: Hermes -> OpenCode -> Copilot pipeline.

Security fixes:
- Input validation
- Safe subprocess execution (no shell=True)
- Path traversal prevention

Usage:
    handoff.py hermes-to-opencode <project> <repo_path> [prompt]
    handoff.py hermes-to-copilot <project> <repo_url> [branch]
    handoff.py create <project> <files...>
"""

import sys
import subprocess
import re
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from torch import NeuromorphicTorch, validate_project_name
from opencode_bridge import prepare_session
from copilot_bridge import main as copilot_main

REPO_URL_PATTERN = re.compile(r'^https?://[a-zA-Z0-9./\-_]+$')
BRANCH_PATTERN = re.compile(r'^[a-zA-Z0-9_\-./]+$')

def validate_repo_path(path: str) -> Path:
    """Validate repository path"""
    p = Path(path).resolve()
    if not p.exists():
        raise ValueError(f"Repository path does not exist: {path}")
    if not p.is_dir():
        raise ValueError(f"Repository path is not a directory: {path}")
    return p

def validate_repo_url(url: str) -> str:
    """Validate repository URL"""
    if not REPO_URL_PATTERN.match(url):
        raise ValueError(f"Invalid repository URL: {url}")
    return url

def validate_branch(branch: str) -> str:
    """Validate branch name"""
    if not BRANCH_PATTERN.match(branch):
        raise ValueError(f"Invalid branch name: {branch}")
    return branch

def handoff_hermes_to_opencode(project: str, repo_path: str, prompt: str = ""):
    """Full Hermes -> OpenCode handoff."""
    project = validate_project_name(project)
    repo = validate_repo_path(repo_path)
    
    print(f"[handoff] Hermes → OpenCode: {project}")
    
    # Step 1: Prepare OpenCode session
    session_file = prepare_session(project, str(repo))
    print(f"[handoff] Session ready: {session_file}")
    
    # Step 2: Launch OpenCode (if prompt provided)
    if prompt:
        # Sanitize prompt - no shell metacharacters
        safe_prompt = prompt[:2000].replace('"', '\\"').replace('`', '\\`').replace('$', '\\$')
        print(f"[handoff] Launching OpenCode with prompt...")
        try:
            result = subprocess.run(
                ["opencode", "--prompt", safe_prompt],
                cwd=str(repo),
                check=False,
                timeout=300,  # 5 minute timeout
                capture_output=True,
                text=True
            )
            print(f"[handoff] OpenCode exited: {result.returncode}")
            if result.stdout:
                print(f"[handoff] stdout: {result.stdout[:500]}")
            if result.stderr:
                print(f"[handoff] stderr: {result.stderr[:500]}")
        except FileNotFoundError:
            print("[handoff] ERROR: opencode not found in PATH")
            print("[handoff] Install: https://opencode.ai")
        except subprocess.TimeoutExpired:
            print("[handoff] ERROR: OpenCode timed out after 5 minutes")
    else:
        print(f"[handoff] Ready. Run: cd {repo} && opencode")


def handoff_hermes_to_copilot(project: str, repo_url: str, branch: str = "main"):
    """Generate Copilot-ready git commands."""
    project = validate_project_name(project)
    repo_url = validate_repo_url(repo_url)
    branch = validate_branch(branch)
    
    print(f"[handoff] Hermes → Copilot: {project}")
    
    # Temporarily replace sys.argv for copilot_bridge
    old_argv = sys.argv
    sys.argv = ["copilot_bridge.py", project, repo_url, branch]
    try:
        copilot_main()
    finally:
        sys.argv = old_argv


def create_torch(project: str, files: list, description: str = ""):
    """Create a new torch."""
    project = validate_project_name(project)
    torch = NeuromorphicTorch(project)
    torch.create(files, description)


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(1)
    
    command = sys.argv[1].lower()
    
    try:
        if command == "create":
            if len(sys.argv) < 4:
                print("Usage: handoff.py create <project> <file1> [file2...]")
                sys.exit(1)
            create_torch(sys.argv[2], sys.argv[3:])
        
        elif command == "hermes-to-opencode":
            if len(sys.argv) < 4:
                print("Usage: handoff.py hermes-to-opencode <project> <repo_path> [prompt]")
                sys.exit(1)
            project = sys.argv[2]
            repo_path = sys.argv[3]
            prompt = sys.argv[4] if len(sys.argv) > 4 else ""
            handoff_hermes_to_opencode(project, repo_path, prompt)
        
        elif command == "hermes-to-copilot":
            if len(sys.argv) < 4:
                print("Usage: handoff.py hermes-to-copilot <project> <repo_url> [branch]")
                sys.exit(1)
            project = sys.argv[2]
            repo_url = sys.argv[3]
            branch = sys.argv[4] if len(sys.argv) > 4 else "main"
            handoff_hermes_to_copilot(project, repo_url, branch)
        
        else:
            print(f"Unknown command: {command}")
            print(__doc__)
            sys.exit(1)
    
    except (ValueError, FileNotFoundError) as e:
        print(f"[handoff] ERROR: {e}")
        sys.exit(1)
    except Exception as e:
        print(f"[handoff] UNEXPECTED ERROR: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()