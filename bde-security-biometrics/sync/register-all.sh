#!/bin/bash
# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
set -euo pipefail
SYNC="bde-sync-client"
SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
REPO="$(cd "$SCRIPT_DIR/.." && pwd)"

echo "Registering BDE services with sync daemon..."

$SYNC register bde-daemon "python3 $REPO/pam/daemon/bde-daemon.py" "sudo systemctl restart bde-daemon.service" >/dev/null || echo "register bde-daemon failed"
$SYNC register bde-patrol "$SCRIPT_DIR/bde-patrol.sh" "" >/dev/null || echo "register bde-patrol failed"
# Only register replika-sync if its script is actually present. It used to point
# at /home/livings/scripts/replika_sync.py, a path that does not exist here, so this
# silently registered a service that could never start.
REPLIKA="$HOME/scripts/replika_sync.py"
if [ -f "$REPLIKA" ]; then
  $SYNC register replika-sync "python3 $REPLIKA" "systemctl --user restart replika-sync.service" >/dev/null || echo "register replika-sync failed"
else
  echo "skip replika-sync (not found at $REPLIKA)"
fi

echo "Registration complete."
$SYNC status
