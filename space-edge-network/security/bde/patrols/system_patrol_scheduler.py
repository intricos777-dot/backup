# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
"""BDE scheduler: run integrity + ADB patrols; supports twice-daily cadence."""
from __future__ import annotations
import json
import os
from datetime import datetime, timezone
from pathlib import Path
from typing import Sequence

from security.bde.patrols.integrity_patrol import IntegrityPatrol
from security.bde.patrols.adb_patrol import AdbPatrol

class SystemPatrolScheduler:
    def __init__(self, store_path: str | Path | None = None, adb_store_path: str | Path | None = None) -> None:
        self.integrity = IntegrityPatrol(store_path=store_path or Path(os.environ.get("SEN_INTEGRITY_STORE", "/tmp/sen-integrity-patrols.json")).expanduser().resolve())
        self.adb = AdbPatrol(store_path=adb_store_path or Path(os.environ.get("SEN_ADB_STORE", "/tmp/sen-adb-patrols.json")).expanduser().resolve())

    def run(self, minds: Sequence[str] | None = None) -> dict:
        integrity_out = self.integrity.run(minds=minds)
        adb_out = self.adb.run(minds=minds)
        return {
            "ran_at": datetime.now(timezone.utc).isoformat(),
            "integrity": integrity_out,
            "adb": adb_out
        }

    def latest(self, limit: int = 10) -> list[dict]:
        path = self.integrity.store_path
        if not path.exists():
            return []
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
            return data[-limit:]
        except Exception:
            return []
