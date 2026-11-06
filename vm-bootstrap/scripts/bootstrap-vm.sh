#!/bin/bash
# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
set -euo pipefail
SPEC="${1:-}"
PROJECT_DIR="${2:-/home/livings/Projects}"
if [ -z "$SPEC" ] || [ ! -f "$SPEC" ]; then
  echo "Usage: $0 <spec.json> [project-dir]"
  exit 1
fi
python3 - "$SPEC" "$PROJECT_DIR" <<'PY'
import json, sys
from pathlib import Path
spec_path = Path(sys.argv[1])
base = Path(sys.argv[2])
spec = json.loads(spec_path.read_text())
for p in spec.get("projects", []):
    name = p["name"]
    vm = p.get("vm", "")
    os_name = p.get("os", "zen")
    memory = p.get("memory", 2048)
    cpus = p.get("cpus", 2)
    target = base / name
    target.mkdir(parents=True, exist_ok=True)
    (target / "vm").mkdir(exist_ok=True)
    (target / "vm" / "bootstrap.json").write_text(json.dumps({
        "vm_name": vm,
        "os": os_name,
        "memory_mb": memory,
        "cpus": cpus,
        "shared_workspace": str(target),
        "guest_tools": ["self-heal.sh", "self-debug.sh", "bde-patrol.sh"],
    }, indent=2))
    print(f"[OK] {name} -> {vm} ({os_name}, {memory}MB, {cpus} vCPU)")
PY
