#!/usr/bin/env bash
# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
set -euo pipefail
apt-get update
apt-get install -y python3 python3-pip nginx git
mkdir -p /opt/q-debug/web-debug
cp /mnt/host/share/web-debug/* /opt/q-debug/web-debug/ || true
cat > /etc/systemd/system/q-debug.service <<'INNER'
[Unit]
Description=Q Debug VM Portal
After=network-online.target
Wants=network-online.target
[Service]
User=root
WorkingDirectory=/opt/q-debug/web-debug
ExecStart=/usr/bin/python3 -m http.server 8080
Restart=always
Environment=PYTHONUNBUFFERED=1
[Install]
WantedBy=multi-user.target
INNER
systemctl daemon-reload
systemctl enable --now q-debug.service
