# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
"""BDE patrol: ADB device integrity scan using lin-antimalware whitehat tools."""
from __future__ import annotations
from datetime import datetime, timezone
from pathlib import Path
from typing import Sequence, Any
import json

try:
    sys_path_here = Path('/home/livings/Projects/lin-antimalware-tools')
    import sys
    sys.path.insert(0, str(sys_path_here))
    from whitehat.adb_integrity import list_devices, device_info, summarize
    from tools.bridge import request, registry
    WHITEHAT_AVAILABLE = True
except Exception:
    WHITEHAT_AVAILABLE = False

class AdbPatrol:
    def __init__(self, store_path: str | Path | None = None) -> None:
        self.store_path = Path(store_path or Path("/tmp/sen-adb-patrols.json")).expanduser().resolve()

    def run(self, minds: Sequence[str] | None = None) -> dict:
        if not WHITEHAT_AVAILABLE:
            return {"error": "whitehat adb scanner unavailable", "ran_at": datetime.now(timezone.utc).isoformat()}
        minds = minds or list(registry().keys())
        authorized = [m for m in minds if request(m, "integrity.read").get("allowed")]
        if not authorized:
            return {"error": "No minds authorized for integrity.read", "ran_at": datetime.now(timezone.utc).isoformat()}

        devices = list_devices()
        payload = {
            "ran_at": datetime.now(timezone.utc).isoformat(),
            "authorized_minds": authorized,
            "devices": [],
            "findings": []
        }
        for dev in devices:
            info = device_info(dev["serial"])
            summary = summarize(info)
            payload["devices"].append(summary)
            if summary.get("suspicious_packages"):
                payload["findings"].append({
                    "type": "suspicious_packages",
                    "device": dev["serial"],
                    "packages": summary["suspicious_packages"]
                })
            if not summary.get("security_patch") or "2024" not in str(summary.get("security_patch","")):
                payload["findings"].append({
                    "type": "outdated_security_patch",
                    "device": dev["serial"],
                    "security_patch": summary.get("security_patch")
                })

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
