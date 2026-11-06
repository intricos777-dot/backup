#!/usr/bin/env python3
# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
"""Lia.CLI memory bridge for biological augmentation patterns.

Reads/writes biological augmentation entries to Lia's memory vault format.
"""
from __future__ import annotations
import json
from pathlib import Path
from typing import Dict, List, Optional
from dataclasses import asdict

# These imports are optional; Lia vault format is plain JSON.
try:
    from bio_augmentation_patterns import AUGMENTATION_PATTERNS, AugmentationPattern
except ImportError:
    AUGMENTATION_PATTERNS = {}
    AugmentationPattern = None

VAULT_PATH = Path("/home/livings/Projects/lia-cli/data/memory/lia-memory.vault.json")

def load_vault() -> Dict:
    if VAULT_PATH.exists():
        return json.loads(VAULT_PATH.read_text())
    return {"version": 1, "entries": {}, "hiddenIndex": {}, "masterKeyHash": ""}

def save_vault(vault: Dict) -> None:
    VAULT_PATH.write_text(json.dumps(vault, indent=2))

def store_augmentation_profile(profile_name: str, profile_data: Dict, visibility: str = "encrypted") -> str:
    """Store a biological augmentation profile in Lia vault."""
    vault = load_vault()
    entry_id = f"bio-aug-{profile_name.lower().replace(' ', '-')}"
    entry = {
        "id": entry_id,
        "timestamp": __import__('datetime').datetime.now().isoformat(),
        "content": json.dumps(profile_data),
        "tags": ["biological-augmentation", "lia-cli", "metals-alloy"],
        "visibility": visibility,
    }
    if visibility == "encrypted":
        entry["signature"] = __import__('hashlib').sha256(json.dumps(profile_data).encode()).hexdigest()[:16]
    vault["entries"][entry_id] = entry
    save_vault(vault)
    return entry_id

def list_augmentation_profiles() -> List[Dict]:
    """List all stored biological augmentation profiles."""
    vault = load_vault()
    results = []
    for entry_id, entry in vault.get("entries", {}).items():
        if "biological-augmentation" in entry.get("tags", []):
            results.append({"id": entry_id, "timestamp": entry.get("timestamp"), "visibility": entry.get("visibility")})
    return sorted(results, key=lambda x: x["timestamp"], reverse=True)

def recall_augmentation_profile(entry_id: str) -> Optional[Dict]:
    """Recall a stored profile by ID."""
    vault = load_vault()
    entry = vault.get("entries", {}).get(entry_id)
    if not entry:
        return None
    try:
        return json.loads(entry["content"])
    except Exception:
        return None

if __name__ == "__main__":
    # Export all known augmentation patterns to Lia vault format
    if AUGMENTATION_PATTERNS:
        print("Storing augmentation patterns to Lia vault...")
        for pid, pattern in AUGMENTATION_PATTERNS.items():
            eid = store_augmentation_profile(pid, asdict(pattern))
            print(f"  Stored: {eid}")
    print("\nCurrent augmentation profiles in Lia vault:")
    for p in list_augmentation_profiles():
        print(f"  {p['id']} ({p['visibility']}) @ {p['timestamp']}")
