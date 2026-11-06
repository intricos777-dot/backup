#!/usr/bin/env bash
# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
# install-bde-root.sh — install the BDE daemon as a system service.
#
# Run:  sudo bash ~/Projects/bde-security-biometrics/scripts/install-bde-root.sh
#
# Deliberately does NOT wire BDE into any PAM stack. Read the note at the end
# before asking it to. Everything else is installed and verified.
#
# Why this exists separately from install-bde.sh: that script points the root
# systemd service at $REPO/.venv, a directory the user owns and can write. A
# root process executing a user-writable interpreter is a privilege-escalation
# path — anything that can write to that venv runs as root. This script builds
# a root-owned venv under /opt/bde/venv instead and never executes user-owned
# code as root.

set -uo pipefail

if [ "$(id -u)" -ne 0 ]; then
  echo "must run as root:  sudo bash $0" >&2
  exit 1
fi

REPO="${BDE_REPO:-/home/livings/Projects/bde-security-biometrics}"
PREFIX=/opt/bde
VENV="$PREFIX/venv"
SOCKET_GROUP="${BDE_SOCKET_GROUP:-shield-admin}"
SOCK="/run/bde-daemon.sock"
PASS=0; FAIL=0
ok()   { printf '  \033[32mPASS\033[0m  %s\n' "$*"; PASS=$((PASS+1)); }
bad()  { printf '  \033[31mFAIL\033[0m  %s\n' "$*"; FAIL=$((FAIL+1)); }
info() { printf '  ----  %s\n' "$*"; }
sec()  { printf '\n\033[1m%s\033[0m\n' "$*"; }

[ -d "$REPO/pam/daemon" ] || { echo "BDE repo not found at $REPO" >&2; exit 1; }

# ---------------------------------------------------------------- 1. venv
sec "1. Root-owned runtime environment"
if [ ! -x "$VENV/bin/python" ]; then
  info "creating $VENV (root-owned)"
  python3 -m venv "$VENV" || { bad "venv creation failed"; exit 1; }
fi
"$VENV/bin/python" -m pip install --quiet --upgrade pip >/dev/null 2>&1
if "$VENV/bin/python" -m pip install --quiet -r "$REPO/requirements.txt" >/dev/null 2>&1; then
  ok "dependencies installed into $VENV"
else
  bad "pip install from requirements.txt failed"
fi
"$VENV/bin/python" -c 'import numpy, sounddevice' 2>/dev/null \
  && ok "numpy + sounddevice import" || bad "imports missing"
chown -R root:root "$PREFIX"
chmod -R go-w "$PREFIX"
[ "$(stat -c '%U' "$VENV/bin/python")" = "root" ] \
  && ok "venv is root-owned (no user-writable interpreter)" \
  || bad "venv is not root-owned"

# ---------------------------------------------------------------- 2. code
sec "2. Daemon and helpers"
install -Dm755 -o root -g root "$REPO/pam/daemon/bde-daemon.py"  "$PREFIX/daemon/bde-daemon.py"
install -Dm755 -o root -g root "$REPO/pam/daemon/bde-touchpad.py" "$PREFIX/daemon/bde-touchpad.py"
install -Dm755 -o root -g root "$REPO/pam/daemon/bde-sensor.py"   "$PREFIX/daemon/bde-sensor.py"
ok "daemon + sensors installed to $PREFIX/daemon (root:root 0755)"

install -Dm755 -o root -g root "$REPO/pam/modules/bde-auth"   /usr/local/bin/bde-auth
install -Dm755 -o root -g root "$REPO/pam/modules/bde-enroll" /usr/local/bin/bde-enroll
install -Dm755 -o root -g root "$REPO/pam/modules/bde-verify" /usr/local/bin/bde-verify
ok "bde-auth, bde-enroll, bde-verify installed to /usr/local/bin"

# ---------------------------------------------------------------- 3. state
sec "3. State directory"
install -d -m 0700 -o root -g root /var/lib/bde-daemon
[ "$(stat -c '%a' /var/lib/bde-daemon)" = "700" ] \
  && ok "/var/lib/bde-daemon mode 700 root:root" || bad "state dir mode wrong"

# ---------------------------------------------------------------- 4. unit
sec "4. systemd service"
cat > /etc/systemd/system/bde-daemon.service <<SVCEOF
[Unit]
Description=BDE behavioural signature daemon
Documentation=file://$REPO/docs/discriminative-measurements.md
After=local-fs.target

[Service]
Type=simple
ExecStart=$VENV/bin/python $PREFIX/daemon/bde-daemon.py
Environment=PYTHONUNBUFFERED=1
Environment=BDE_SOCK=$SOCK
Environment=BDE_SOCKET_GROUP=$SOCKET_GROUP
Environment=BDE_ALLOWED_IDENTITY=${BDE_ALLOWED_IDENTITY:-livings}
Restart=on-failure
RestartSec=5

# Hardening. The daemon reads input devices and writes /var/lib/bde-daemon;
# everything else is denied. RuntimeDirectory gives it a root-owned /run path
# for the socket so /run itself is never written to directly.
RuntimeDirectory=bde-daemon
RuntimeDirectoryMode=0755
NoNewPrivileges=yes
PrivateTmp=yes
ProtectSystem=strict
ProtectHome=read-only
ReadWritePaths=/var/lib/bde-daemon
ProtectKernelTunables=yes
ProtectKernelModules=yes
ProtectKernelLogs=yes
ProtectControlGroups=yes
ProtectClock=yes
ProtectHostname=yes
RestrictSUIDSGID=yes
RestrictRealtime=yes
LockPersonality=yes
RestrictNamespaces=yes
SystemCallArchitectures=native
RestrictAddressFamilies=AF_UNIX
CapabilityBoundingSet=CAP_DAC_READ_SEARCH
AmbientCapabilities=CAP_DAC_READ_SEARCH
UMask=0077
# MemoryDenyWriteExecute intentionally NOT set: safe for CPython, but leave it
# off if any dependency ever pulls in a JIT.

[Install]
WantedBy=multi-user.target
SVCEOF
systemctl daemon-reload
ok "unit written"

# The unit uses RuntimeDirectory, so the socket lands in /run/bde-daemon/.
# Point BDE_SOCK at that path so daemon and helpers agree.
sed -i "s|^Environment=BDE_SOCK=.*|Environment=BDE_SOCK=/run/bde-daemon/bde-daemon.sock|" \
  /etc/systemd/system/bde-daemon.service
SOCK=/run/bde-daemon/bde-daemon.sock
systemctl daemon-reload

systemctl enable --now bde-daemon.service >/dev/null 2>&1
sleep 3
systemctl is-active --quiet bde-daemon.service \
  && ok "bde-daemon.service active" || bad "bde-daemon.service not active"

for i in $(seq 1 15); do [ -S "$SOCK" ] && break; sleep 1; done
if [ -S "$SOCK" ]; then
  ok "socket present: $SOCK ($(stat -c '%a %U:%G' "$SOCK"))"
else
  bad "socket missing: $SOCK"
fi

# ---------------------------------------------------------------- 5. verify
sec "5. Functional verification (as the invoking user)"
TARGET="${SUDO_USER:-livings}"
if [ -S "$SOCK" ]; then
  if sudo -u "$TARGET" /usr/local/bin/bde-verify "$TARGET" >/tmp/bde-verify.out 2>&1; then
    ok "bde-verify ran for $TARGET"
  else
    info "bde-verify exit $? (no profile yet is expected before enrollment)"
  fi
  sed 's/^/        /' /tmp/bde-verify.out | head -12
  rm -f /tmp/bde-verify.out
fi

sec "6. Peer-uid authorisation (the security fix)"
# An unprivileged process must NOT be able to enroll. Enroll requires root.
if sudo -u "$TARGET" python3 - <<'PY' 2>/dev/null
import json, os, socket, sys
sock = "/run/bde-daemon/bde-daemon.sock"
s = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
s.settimeout(10); s.connect(sock)
s.sendall(json.dumps({"action": "enroll", "identity": sys.argv[1] if len(sys.argv)>1 else "livings", "payload": "00"}).encode())
buf = b""
while True:
    c = s.recv(4096)
    if not c: break
    buf += c
    if b"\n" in buf: break
body = buf.decode(errors="replace").split("\r\n\r\n", 1)[-1]
r = json.loads(body or "{}")
sys.exit(0 if r.get("reason") == "unauthorised" else 1)
PY
then
  ok "unprivileged enroll correctly refused"
else
  bad "unprivileged enroll was NOT refused — check _authorised()"
fi

# ---------------------------------------------------------------- summary
sec "Summary"
echo
echo "  PASS: $PASS   FAIL: $FAIL"
echo
cat <<'NOTE'
  NOT DONE ON PURPOSE: no PAM wiring.

  BDE cannot identify a person. Measured on this machine:

    audio path    : two INDEPENDENT ambient recordings correlate 0.999
                    against a 0.85 threshold, and an attacker's own fan or
                    speaker also passes. It fingerprints the room.
    touchpad path : a completely different touch pattern correlates 0.912,
                    also above threshold. Absolute finger position dominates
                    the vector, so any input scores high.

  There is also no heart or brain sensor on this machine. No ECG, no EEG, no
  chest strap, no headset — nothing on USB or Bluetooth. A microphone cannot
  measure either. Recording cardiac or neural signals needs hardware you do not
  currently have attached (e.g. a Polar H10 chest strap for ECG, or a Muse /
  OpenBCI headset for EEG).

  Consequence: wiring this as `auth sufficient` would let anyone in, and
  `auth required` would lock you out. Neither is acceptable, so it is left
  unwired.

  To enroll (as root, the only permitted path):
    sudo bde-enroll livings

  To test:
    bde-verify livings

  See docs/discriminative-measurements.md for the numbers.
NOTE
exit $([ "$FAIL" -eq 0 ] && echo 0 || echo 1)
