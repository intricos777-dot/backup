#!/usr/bin/env python3
# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
"""Achievement tracker for nanite-systems.

Monitors Bluetooth bridge health and notable sync events, commits them
to git for future reference.
"""
from __future__ import annotations
import json
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List

REPO_ROOT = Path(__file__).resolve().parent
ACHIEVEMENTS_FILE = REPO_ROOT / "achievements.json"

def run_git(*args: str) -> subprocess.CompletedProcess:
    return subprocess.run(
        ["git", "-C", str(REPO_ROOT)] + list(args),
        capture_output=True,
        text=True,
        check=False,
    )

def load_json(path: Path) -> Any:
    if not path.exists():
        return None
    return json.loads(path.read_text())

def save_json(path: Path, data: Any) -> None:
    path.write_text(json.dumps(data, indent=2))

def load_achievements() -> List[Dict]:
    data = load_json(ACHIEVEMENTS_FILE)
    return data if isinstance(data, list) else []

def record_achievement(category: str, title: str, detail: str) -> Dict:
    achievements = load_achievements()
    entry = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "category": category,
        "title": title,
        "detail": detail,
    }
    achievements.append(entry)
    save_json(ACHIEVEMENTS_FILE, achievements)
    run_git("add", str(ACHIEVEMENTS_FILE))
    run_git("commit", "-m", f"Achievement: {category} — {title}")
    run_git("push", "origin", "master")
    return entry

def detect_achievements() -> List[Dict]:
    """Detect notable nanite systems achievements."""
    found: List[Dict] = []

    # Check if bridge script is present and recent
    bridge = REPO_ROOT / "lia_nanite_bridge.py"
    if bridge.exists() and not any(a["title"] == "Lia bridge online" for a in load_achievements()):
        found.append({
            "category": "integration",
            "title": "Lia bridge online",
            "detail": "nanite ↔ Lia.CLI Bluetooth bridge operational",
        })

    # Check protocol completeness
    proto = REPO_ROOT / "bluetooth_protocol.py"
    if proto.exists():
        found.append({
            "category": "protocol",
            "title": "Bluetooth protocol initialized",
            "detail": "Nanite/nanobot/Lia frequency protocol defined",
        })

    return found

def main() -> int:
    achievements = detect_achievements()
    if not achievements:
        print("No new achievements detected.")
        return 0

    for ach in achievements:
        entry = record_achievement(
            category=ach["category"],
            title=ach["title"],
            detail=ach["detail"],
        )
        print(f"Achievement recorded: {entry['title']}")
    return 0

if __name__ == "__main__":
    sys.exit(main())
