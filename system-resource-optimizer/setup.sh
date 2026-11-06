#!/usr/bin/env bash
# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
# Setup script for system-resource-optimizer
set -euo pipefail

REPO_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
SERVICE_NAME="system-resource-optimizer"

# Create systemd user service (monitor/daemon mode - no root needed).
# Root-level apply is a separate, deliberate step:  sudo sysalloc apply
mkdir -p ~/.config/systemd/user

cat > ~/.config/systemd/user/${SERVICE_NAME}.service << EOF
[Unit]
Description=System Resource Optimizer Monitor
After=default.target

[Service]
Type=simple
WorkingDirectory=${REPO_DIR}
ExecStart=/usr/bin/python3 ${REPO_DIR}/auto_optimizer.py daemon --interval 120
Restart=always
RestartSec=300
Environment=PYTHONUNBUFFERED=1

[Install]
WantedBy=default.target
EOF

# Create log directory
mkdir -p ~/.hermes/logs

# Enable and start service
systemctl --user daemon-reload
systemctl --user enable ${SERVICE_NAME}.service
systemctl --user start ${SERVICE_NAME}.service

echo "Monitor service ${SERVICE_NAME} started."
echo "  status:  systemctl --user status ${SERVICE_NAME}.service"
echo "  view:    sysalloc status | monitor"
echo "  apply:   sudo sysalloc apply        # reconcile RAM/zram/tmpfs"
echo "  vram:    sudo sysalloc vram --power-limit 55"
echo "  undo:    sudo sysalloc undo"
echo "Logs: ~/.hermes/logs/system-optimizer.log"