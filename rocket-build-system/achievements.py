#!/usr/bin/env python3
# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
"""Achievement tracker for rocket-build-system.

Monitors builds, detects notable achievements, and commits them to git
for future reference and GitHub history.
"""
from __future__ import annotations
import json
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional

REPO_ROOT = Path(__file__).resolve().parent
BEST_FILE = REPO_ROOT / "best_blueprint.json"
RANKED_FILE = REPO_ROOT / "results.json"
ACHIEVEMENTS_FILE = REPO_ROOT / "achievements.json"

def run_git(*args: str) -> subprocess.CompletedProcess:
    """Run a git command in the repo root."""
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

def record_achievement(category: str, title: str, detail: str, blueprint: Optional[Dict] = None) -> Dict:
    """Record a new achievement and commit it to git."""
    achievements = load_achievements()
    entry = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "category": category,
        "title": title,
        "detail": detail,
        "blueprint": blueprint,
    }
    achievements.append(entry)
    save_json(ACHIEVEMENTS_FILE, achievements)

    # Git commit
    run_git("add", str(ACHIEVEMENTS_FILE))
    msg = f"Achievement: {category} — {title}"
    res = run_git("commit", "-m", msg)
    if res.returncode == 0:
        run_git("push", "origin", "master")
    return entry

def detect_achievements() -> List[Dict]:
    """Scan current build state and detect notable achievements."""
    found: List[Dict] = []
    best = load_json(BEST_FILE)
    ranked = load_json(RANKED_FILE)

    if not best or not ranked:
        return found

    score = best.get("score", 0)
    twr = best.get("twr", 0)
    status = best.get("status", "UNKNOWN")

    # High score milestone
    if score >= 90:
        found.append({
            "category": "performance",
            "title": "Elite score achieved",
            "detail": f"Best rocket score {score} (TWR {twr}, {status})",
            "blueprint": best,
        })

    # Perfect TWR
    if twr >= 100:
        found.append({
            "category": "performance",
            "title": "Supreme TWR milestone",
            "detail": f"TWR reached {twr}",
            "blueprint": best,
        })

    # Fleet quality
    ranked_list = ranked.get("ranked", []) if isinstance(ranked, dict) else []
    passes = sum(1 for r in ranked_list if isinstance(r, dict) and r.get("status") == "PASS")
    if passes >= 1:
        found.append({
            "category": "fleet",
            "title": "Fleet excellence",
            "detail": f"{passes}/{len(ranked_list)} rockets passed ranking",
            "blueprint": best,
        })
    if passes == len(ranked_list) and len(ranked_list) > 0:
        found.append({
            "category": "fleet",
            "title": "Perfect fleet validation",
            "detail": f"All {len(ranked_list)} ranked rockets passed",
            "blueprint": best,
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
            blueprint=ach.get("blueprint"),
        )
        print(f"Achievement recorded: {entry['title']}")
    return 0

if __name__ == "__main__":
    sys.exit(main())
