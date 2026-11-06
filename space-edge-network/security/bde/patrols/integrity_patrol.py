# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
"""BDE patrol: system integrity scan using whitehat tools."""
from __future__ import annotations
import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Sequence

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent.parent / "lin-antimalware-tools"))
from whitehat.scanner import scan_projects, scan_network, scan_processes
from tools.bridge import request, registry
WHITEHAT_AVAILABLE = True

class IntegrityPatrol:
    def __init__(self, store_path: str | Path | None = None) -> None:
        self.store_path = Path(store_path or Path("/tmp/sen-integrity-patrols.json")).expanduser().resolve()

    def run(self, minds: Sequence[str] | None = None) -> dict:
        if not WHITEHAT_AVAILABLE:
            return {"error": "whitehat scanner unavailable", "ran_at": datetime.now(timezone.utc).isoformat()}
        minds = minds or list(registry().keys())
        authorized = [m for m in minds if request(m, "integrity.read").get("allowed")]
        if not authorized:
            return {"error": "No minds authorized for integrity.read", "ran_at": datetime.now(timezone.utc).isoformat()}

        project_scan = scan_projects(max_files=150)
        network_scan = scan_network()
        process_scan = scan_processes()

        payload = {
            "ran_at": datetime.now(timezone.utc).isoformat(),
            "authorized_minds": authorized,
            "project_scan": {"files": project_scan.get("files"), "errors": project_scan.get("errors", [])},
            "network_scan": {"listeners": network_scan.get("listeners", [])},
            "process_scan": {"process_count": len(process_scan.get("processes", []))},
            "findings": []
        }

        new_listeners = [line for line in payload["network_scan"]["listeners"]]
        if new_listeners:
            payload["findings"].append({"type": "network_listeners", "count": len(new_listeners), "detail": new_listeners[:10]})

        self._save(payload)
        return payload

    def _save(self, payload: dict) -> None:
        data = []
        if self.store_path.exists():
            try:
                data = json.loads(self.store_path.read_text(encoding="utf-8"))
            except Exception:
                data = []
        data.append(payload)
        self.store_path.write_text(json.dumps(data, indent=2), encoding="utf-8")
