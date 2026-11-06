#!/bin/bash
# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
# BDE Security Biometrics Installer for Garuda/Arch Linux
set -euo pipefail

BDE_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
VENV_PYTHON="$BDE_DIR/.venv/bin/python"

echo "=== BDE Security Biometrics Installer ==="

# 1) Ensure venv and deps
if [ ! -f "$VENV_PYTHON" ]; then
    bash "$BDE_DIR/scripts/bootstrap-venv.sh"
fi

# 2) Install daemon
echo "[*] Installing BDE daemon..."
sudo install -Dm755 "$BDE_DIR/pam/daemon/bde-daemon.py" /opt/bde/daemon/bde-daemon.py
sudo install -Dm755 "$BDE_DIR/pam/daemon/bde-sensor.py" /opt/bde/daemon/bde-sensor.py
sudo install -Dm755 "$BDE_DIR/pam/daemon/bde-touchpad.py" /opt/bde/daemon/bde-touchpad.py

# 3) Install PAM helpers
echo "[*] Installing PAM helpers..."
sudo install -Dm755 "$BDE_DIR/pam/modules/bde-auth" /usr/local/bin/bde-auth
sudo install -Dm755 "$BDE_DIR/pam/modules/bde-enroll" /usr/local/bin/bde-enroll
sudo install -Dm755 "$BDE_DIR/pam/modules/bde-verify" /usr/local/bin/bde-verify

# 4) Install systemd service
echo "[*] Installing systemd service..."
sudo tee /etc/systemd/system/bde-daemon.service > /dev/null << SVCEOF
[Unit]
Description=BDE Bioelectrical Biometrics Daemon
After=network.target

[Service]
Type=simple
ExecStart=$VENV_PYTHON /opt/bde/daemon/bde-daemon.py
Restart=on-failure
RestartSec=5
Environment=PYTHONUNBUFFERED=1

[Install]
WantedBy=multi-user.target
SVCEOF

# 5) Install PAM config
echo "[*] Installing PAM config..."
sudo install -Dm644 "$BDE_DIR/pam/modules/bde-auth.pam" /etc/pam.d/bde-auth

# 6) Create state directory
echo "[*] Creating state directory..."
sudo mkdir -p /var/lib/bde-daemon
sudo chmod 700 /var/lib/bde-daemon

# 7) Enable and start daemon
echo "[*] Starting BDE daemon..."
sudo systemctl daemon-reload
sudo systemctl enable --now bde-daemon.service

# 8) Wait for socket
# The daemon runs as a system service and listens on /run/bde-daemon.sock. The
# old check looked for /var/run/bde-daemon.sock, which is a different path from
# the one the daemon binds, so it always reported failure.
echo "[*] Waiting for daemon socket..."
SOCK="${BDE_SOCK:-/run/bde-daemon.sock}"
for i in $(seq 1 10); do
    if [ -S "$SOCK" ]; then
        echo "  Socket ready: $SOCK"
        break
    fi
    sleep 1
done

if [ ! -S "$SOCK" ]; then
    echo "  WARNING: socket $SOCK not found after 10s. Check: systemctl status bde-daemon"
fi

echo ""
echo "=== BDE Security Biometrics Installed ==="
echo ""
echo "Commands:"
echo "  bde-enroll [user]     - Enroll bioelectric profile (5 samples)"
echo "  bde-verify  [user]    - Test bioelectric verification"
echo "  bde-auth              - PAM helper (called by system)"
echo ""
echo "Next steps:"
echo "  1. Enroll:  bde-enroll livings"
echo "  2. Test:    bde-verify livings"
echo "  3. Add to PAM (see docs/pam-bde-integration.md)"
