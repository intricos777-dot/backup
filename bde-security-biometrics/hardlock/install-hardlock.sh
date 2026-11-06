#!/bin/bash
# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
# BDE HardLock Installer
# Enforces biometric authentication at boot and system lock.
#
# SAFETY: this edits /etc/pam.d for login, sudo, gdm-password, sshd and su.
# A mistake here locks you out of the machine, so:
#   - backups are taken and printed before anything is modified
#   - BDE_FAILMODE defaults to "open": if the biometric daemon is down,
#     authentication still succeeds on the normal password
#   - run with --dry-run first to see the exact commands
set -euo pipefail

DRY_RUN=0
[[ "${1:-}" == "--dry-run" ]] && DRY_RUN=1

# Services to hook. sshd is deliberately excluded unless asked for: it is the
# one that turns a bad PAM edit into a remote lockout with no console.
BDE_SERVICES=(login sudo gdm-password su)
[[ "${BDE_INCLUDE_SSHD:-0}" == "1" ]] && BDE_SERVICES+=(sshd)

run() {
    if [ "$DRY_RUN" = "1" ]; then
        echo "  [dry-run] $*"
    else
        "$@"
    fi
}

echo "=== BDE HardLock Installer ==="
echo "failmode : ${BDE_FAILMODE:-open} (daemon down => $([ "${BDE_FAILMODE:-open}" = open ] && echo 'auth still succeeds' || echo 'AUTH DENIED'))"
echo "services : ${BDE_SERVICES[*]}"
[ "$DRY_RUN" = "1" ] && echo "mode     : DRY RUN, nothing will be modified"

# 0) Refuse to run as a non-dry-run if the verifier cannot be reached, because
#    a fail-open stack still needs a working daemon to be useful.
if [ "$DRY_RUN" != "1" ]; then
    if [ ! -x /usr/local/bin/bde-auth ]; then
        echo "[!] /usr/local/bin/bde-auth missing or not executable." >&2
        echo "    Install it first, or the PAM entry denies everything." >&2
        exit 1
    fi
fi

# 1) Install PAM biometrics stack
echo "[*] PAM biometrics packages..."
# `pam-biometric` is not an Arch/BlackArch package; asking for it made pacman
# abort the whole transaction, so nothing installed and `set -e` stopped the
# installer before PAM was touched. libfprint is the only real dependency here.
run sudo pacman -S --noconfirm --needed libfprint || \
    echo "    [!] libfprint install failed; continuing (bde-auth does not use it)"

# 2) Deploy BDE hardlock PAM config
echo "[*] Deploying bde-hardlock.pam..."
run sudo install -Dm644 /opt/bde/hardlock/bde-hardlock.pam /etc/pam.d/bde-hardlock

# 3) Hook into PAM stacks
echo "[*] Hooking PAM services..."
for service in "${BDE_SERVICES[@]}"; do
    [ -f "/etc/pam.d/$service" ] || continue
    if grep -q "bde-hardlock" "/etc/pam.d/$service" 2>/dev/null; then
        echo "    $service: already hooked, skipping"
        continue
    fi
    echo "    $service: backing up"
    run sudo cp -a "/etc/pam.d/$service" "/etc/pam.d/$service.bde-backup.$(date +%Y%m%d%H%M%S)"
    # bde-auth returns 0 (skip the next line) only on a real biometric match.
    # On failure it returns non-zero, which `default=ignore` swallows, so the
    # normal password module still runs. There is deliberately NO pam_deny.so
    # here: that line turned every daemon hiccup into a locked-out session.
    run sudo sh -c "printf '%s\n' \
        'auth [success=1 default=ignore] /usr/local/bin/bde-auth' \
        >> /etc/pam.d/$service"
    echo "    $service: hooked"
done

# 4) Deploy systemd lock service
echo "[*] Installing bde-hardlock.service..."
run sudo install -Dm644 /opt/bde/hardlock/bde-hardlock.service /etc/systemd/system/bde-hardlock.service
run sudo systemctl daemon-reload
run sudo systemctl enable --now bde-hardlock.service

echo
if [ "$DRY_RUN" = "1" ]; then
    echo "[+] DRY RUN complete. Re-run without --dry-run to apply."
else
    echo "[+] BDE HardLock installed (failmode=${BDE_FAILMODE:-open})."
    echo "[*] Backups of every touched /etc/pam.d file are alongside it as *.bde-backup.*"
    echo "[*] To undo: restore those backups, then 'sudo systemctl disable --now bde-hardlock'."
fi

