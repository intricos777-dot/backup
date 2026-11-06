#!/usr/bin/env bash
# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
set -uo pipefail

ACCOUNT="livingsin"
REPO="/home/livingsin/Projects/zen-hardening"
BK="/var/backups/root-access-repair-$(date +%Y%m%d_%H%M%S)"

say()  { printf '  %s\n' "$*"; }
ok()   { printf '  [ok]   %s\n' "$*"; }
warn() { printf '  [warn] %s\n' "$*"; }

[ "$(id -u)" -eq 0 ] || { echo "must run as root" >&2; exit 1; }

echo "=== ROOT ACCESS REPAIR — $(hostname) — $(date -Is) ==="
mkdir -p "$BK"
say "backups: $BK"

echo
echo "-- 1. faillock tally --"
mkdir -p /var/lib/faillock /var/run/faillock
for f in /var/lib/faillock/* /var/run/faillock/*; do
  [ -f "$f" ] || continue
  : > "$f"
done
if command -v faillock >/dev/null 2>&1; then
  faillock --user "$ACCOUNT" --reset >/dev/null 2>&1 || true
fi
ok "faillock tallies cleared"

echo
echo "-- 2. faillock config (saved known-good profile) --"
cp -a /etc/security/faillock.conf "$BK/faillock.conf.orig" 2>/dev/null || true
if [ -f "$REPO/faillock.conf" ]; then
  install -m 0644 -o root -g root "$REPO/faillock.conf" /etc/security/faillock.conf
  grep -q '^dir =' /etc/security/faillock.conf || printf '\ndir = /var/lib/faillock\n' >> /etc/security/faillock.conf
  ok "restored $REPO/faillock.conf"
else
  warn "$REPO/faillock.conf missing — left config alone"
fi
if getent group shield-admin >/dev/null 2>&1; then
  usermod -aG shield-admin "$ACCOUNT" && ok "$ACCOUNT kept in shield-admin (lockout exemption)"
else
  groupadd --system shield-admin && usermod -aG shield-admin "$ACCOUNT" && ok "created shield-admin and added $ACCOUNT"
fi

echo
echo "-- 3. sudoers recovery --"
if [ -x "$REPO/RECOVER-SUDO.sh" ]; then
  PKEXEC_UID="$(id -u "$ACCOUNT")" bash "$REPO/RECOVER-SUDO.sh" || warn "RECOVER-SUDO.sh reported an issue"
else
  warn "$REPO/RECOVER-SUDO.sh missing"
fi

echo
echo "-- 4. PAM / BDE cleanup --"
for p in /etc/pam.d/system-auth /etc/pam.d/system-login /etc/pam.d/sudo /etc/pam.d/su /etc/pam.d/sddm /etc/pam.d/sddm-autologin /etc/pam.d/login; do
  [ -f "$p" ] || continue
  if grep -qE '^[^#].*(pam_bde|bde-auth|bde-hardlock)' "$p"; then
    cp -a "$p" "$BK/$(basename "$p").bde"
    sed -i -E '/^[^#].*(pam_bde|bde-auth|bde-hardlock)/d' "$p"
    ok "removed BDE PAM lines from $p"
  fi
  if grep -qE '^[[:space:]]*auth[[:space:]]+required[[:space:]]+pam_deny\.so' "$p"; then
    cp -a "$p" "$BK/$(basename "$p").deny"
    sed -i -E 's|^([[:space:]]*auth[[:space:]]+required[[:space:]]+pam_deny\.so)|# disabled by root-access-repair: \1|' "$p"
    ok "disabled auth pam_deny in $p"
  fi
done
for p in /etc/pam.d/system-auth /etc/pam.d/sudo /etc/pam.d/su; do
  grep -q 'pam_unix.so' "$p" && ok "$p has pam_unix" || warn "$p is missing pam_unix"
done

echo
echo "-- 5. verification --"
visudo -c >/dev/null 2>&1 && ok "sudoers parses" || warn "sudoers failed visudo -c"
if grep -rqsE '^[[:space:]]*%wheel[[:space:]]+ALL=' /etc/sudoers /etc/sudoers.d/ 2>/dev/null; then
  ok "%wheel sudo rule present"
else
  warn "%wheel sudo rule missing"
fi
if systemctl is-active --quiet sshd 2>/dev/null; then
  systemctl reload sshd >/dev/null 2>&1 && ok "sshd reloaded (PasswordAuthentication no)" || warn "sshd reload failed"
fi

echo
echo "-- faillock status --"
faillock --user "$ACCOUNT" 2>/dev/null || true
echo
echo "=== DONE — reboot recommended: systemctl reboot ==="
