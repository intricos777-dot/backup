#!/bin/bash
# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
# BDE System Integrity Patrol — twice-daily AI mind + whitehat integrity + ADB sweep
# Logs: /home/livings/.hermes/logs/bde-system-integrity.log
set -uo pipefail
LOG="/home/livings/.hermes/logs/bde-system-integrity.log"
mkdir -p "$(dirname "$LOG")"
ts() { date '+%Y-%m-%d %H:%M:%S'; }

echo "[$(ts)] === BDE System Integrity Patrol start ===" >> "$LOG"

PY="/home/livings/Projects/space-edge-network/security/bde/patrols/system_patrol_scheduler.py"
if [ -f "$PY" ]; then
  cd /home/livings/Projects/space-edge-network
  PYTHONPATH="/home/livings/Projects/space-edge-network:/home/livings/Projects/lin-antimalware-tools" \
    python3 - <<'PY' >> "$LOG" 2>&1 || echo "[$(ts)] FAIL python integrity+adb patrol" >> "$LOG"
import sys
from pathlib import Path
sys.path.insert(0, '/home/livings/Projects/space-edge-network')
from security.bde.patrols.system_patrol_scheduler import SystemPatrolScheduler
sch = SystemPatrolScheduler(
    store_path=Path('/tmp/sen-integrity-patrols-bde.json'),
    adb_store_path=Path('/tmp/sen-adb-patrols-bde.json')
)
out = sch.run(['Lia','engineer','designer','living_sin','narrator-ansem'])
print('BDE integrity patrol:', out.get('ran_at'), 'minds=', out.get('integrity',{}).get('authorized_minds'))
print('project files=', out.get('integrity',{}).get('project_scan',{}).get('files'), 'listeners=', len(out.get('integrity',{}).get('network_scan',{}).get('listeners',[])), 'processes=', out.get('integrity',{}).get('process_scan',{}).get('process_count'))
print('ADB devices=', len(out.get('adb',{}).get('devices',[])))
for finding in out.get('integrity',{}).get('findings', []):
    print('INTEGRITY FINDING:', finding)
for finding in out.get('adb',{}).get('findings', []):
    print('ADB FINDING:', finding)
PY
else
  echo "[$(ts)] FAIL missing $PY" >> "$LOG"
fi

echo "[$(ts)] === BDE System Integrity Patrol end ===" >> "$LOG"
