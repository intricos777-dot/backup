#!/bin/bash
# =============================================================================
# ROOT FLEET APPLY  —  run as:  sudo bash /home/livingsin/root-fleet-apply.sh
#
# Covers all sudo-requiring items from MASTER-TODO-2026-10-26.txt and
# MASTER-TODO-2026-10-31.txt (P0 root repair + fleet system changes).
# Idempotent: safe to re-run. Prints what it changed.
#
# JUDGMENT CALLS LEFT TO YOU (not automated):
#   * root fsck — cannot fsck a mounted root fs; needs reboot/live USB
#   * arpwatch — enable it or remove it intentionally (root units)
#   * component-resource-director — enable only after supplying real miner
#     unit names (IOWeight needs root delegation change, done below)
#   * living-sin-secrets — review before committing secrets (already excluded)
# =============================================================================
set -uo pipefail

HOME_DIR="/home/livingsin"
OK=0; WARN=0
say()  { echo "  $*"; }
note() { echo "  [note] $*"; WARN=$((WARN+1)); }

echo "=== ROOT FLEET APPLY — $(hostname) — $(date -Is) ==="
echo "USER home: $HOME_DIR"
echo

# ---------------------------------------------------------------------------
# 1. Sudoers file permissions 0750 -> 0440  (P0)
# ---------------------------------------------------------------------------
echo "--- [1/11] sudoers permissions ---"
for f in /etc/sudoers.d/editor /etc/sudoers.d/insults /etc/sudoers.d/pwfeedback /etc/sudoers.d/opencode; do
  if [ -e "$f" ]; then
    cur=$(stat -c '%a' "$f")
    if [ "$cur" != "440" ]; then
      chmod 0440 "$f" && say "chmod 0440 $f (was $cur)"
    else
      say "$f already 0440"
    fi
  else
    say "$f absent (skip)"
  fi
done
if visudo -c >/dev/null 2>&1; then say "sudoers syntax OK"; else note "sudoers syntax check FAILED — review before logout"; fi

# ---------------------------------------------------------------------------
# 2. faillock persistence — dir = /var/lib/faillock  (P0)
# ---------------------------------------------------------------------------
echo "--- [2/11] faillock persistence ---"
mkdir -p /var/lib/faillock && say "/var/lib/faillock created"
if [ -f /etc/security/faillock.conf ]; then
  if grep -q '^dir =' /etc/security/faillock.conf; then
    sed -i 's#^dir =.*#dir = /var/lib/faillock#' /etc/security/faillock.conf
    say "faillock.conf dir -> /var/lib/faillock"
  else
    printf '\ndir = /var/lib/faillock\n' >> /etc/security/faillock.conf
    say "faillock.conf dir appended"
  fi
else
  note "/etc/security/faillock.conf absent — created /var/lib/faillock dir only"
fi

# ---------------------------------------------------------------------------
# 3. plugdev group missing  (P0)
# ---------------------------------------------------------------------------
echo "--- [3/11] plugdev group ---"
if getent group plugdev >/dev/null 2>&1; then say "plugdev already exists"; else groupadd plugdev && say "plugdev created"; fi

# ---------------------------------------------------------------------------
# 4. /boot/efi permissions (0700 -> 0755) so bootctl works as user  (P0)
# ---------------------------------------------------------------------------
echo "--- [4/11] /boot/efi permissions ---"
if [ -d /boot/efi ]; then
  chown root:root /boot/efi && chmod 0755 /boot/efi && say "/boot/efi -> 0755 root:root"
else note "/boot/efi absent"; fi

# ---------------------------------------------------------------------------
# 5. SSH PasswordAuthentication hardening  (P0 + fleet Item 1)
# ---------------------------------------------------------------------------
echo "--- [5/11] SSH PasswordAuthentication no ---"
mkdir -p /etc/ssh/sshd_config.d
if ! grep -q '^PasswordAuthentication no' /etc/ssh/sshd_config.d/99-password-auth.conf 2>/dev/null; then
  printf 'PasswordAuthentication no\n' > /etc/ssh/sshd_config.d/99-password-auth.conf
  say "wrote /etc/ssh/sshd_config.d/99-password-auth.conf"
else say "99-password-auth.conf already set"; fi
if ! grep -q 'Include /etc/ssh/sshd_config.d/*.conf' /etc/ssh/sshd_config 2>/dev/null; then
  printf '\nInclude /etc/ssh/sshd_config.d/*.conf\n' >> /etc/ssh/sshd_config
  say "added Include dir to sshd_config"
fi
systemctl reload sshd 2>/dev/null || systemctl restart sshd 2>/dev/null || note "sshd reload/restart not available (sshd may be inactive — applies on next start)"

# ---------------------------------------------------------------------------
# 6. IOWeight cgroup delegation  (fleet Item 2 + component-resource-director)
# ---------------------------------------------------------------------------
echo "--- [6/11] IOWeight delegation ---"
mkdir -p /etc/systemd/system/user@1000.service.d
cat > /etc/systemd/system/user@1000.service.d/override.conf <<'EOF'
[Service]
Delegate=cpu cpuset io memory pids
EOF
systemctl daemon-reload && say "IOWeight delegation written + daemon-reload"

# ---------------------------------------------------------------------------
# 7. [community] repo in pacman.conf  (fleet Item 4)
# ---------------------------------------------------------------------------
echo "--- [7/11] [community] repo ---"
if grep -q '^\[community\]' /etc/pacman.conf 2>/dev/null; then say "[community] already present"; else
  cat >> /etc/pacman.conf <<'EOF'

[community]
Include = /etc/pacman.d/mirrorlist
EOF
  say "[community] added to pacman.conf (note: Arch merged [community] into [extra]; verify mirror availability)"
fi

# ---------------------------------------------------------------------------
# 8. archiso for Zen ISO build  (fleet Item 3)
# ---------------------------------------------------------------------------
echo "--- [8/11] archiso install ---"
if command -v pacman >/dev/null 2>&1; then
  pacman -S --needed --noconfirm archiso >/dev/null 2>&1 && say "archiso installed" || note "archiso install failed (network/mirrors?)"
else note "pacman absent — skip archiso"; fi

# ---------------------------------------------------------------------------
# 9. USB device admission control — shield-kitty (corrected path)  (fleet Item 5)
# ---------------------------------------------------------------------------
echo "--- [9/11] USB admission control (shield-kitty) ---"
INSTALL="$HOME_DIR/Projects/shield-kitty/device-blacklist/install.sh"
if [ -x "$INSTALL" ]; then
  bash "$INSTALL" >/dev/null 2>&1 && say "shield-kitty device-blacklist installed" || note "shield-kitty install.sh non-zero exit"
elif [ -e /home/livings/Projects/shield-kitty/device-blacklist/install.sh ]; then
  note "OLD /home/livings path found — use $INSTALL instead"
else note "shield-kitty install.sh not found at $INSTALL"; fi

# ---------------------------------------------------------------------------
# 10. arpwatch spoof root-unit Documentation path (%h -> /root)  (P2)
# ---------------------------------------------------------------------------
echo "--- [10/11] arpwatch root-unit Documentation paths ---"
arp_fixed=0
for u in /etc/systemd/system/arpwatch-spoof*.service /usr/lib/systemd/system/arpwatch-spoof*.service; do
  [ -e "$u" ] || continue
  if grep -q 'Documentation=file://%h' "$u" 2>/dev/null; then
    sed -i 's#Documentation=file://%h/#Documentation=file://\/root\/#g' "$u"
    say "patched Documentation path in $u (%h -> /root)"
    arp_fixed=1
  fi
done
[ "$arp_fixed" = "1" ] && systemctl daemon-reload
[ "$arp_fixed" = "0" ] && say "no arpwatch-spoof root units with file://%h found"
note "DECISION: enable arpwatch or remove it intentionally — root units reference %h (now /root)"

# ---------------------------------------------------------------------------
# 11. btrfs scrub  (P0)
# ---------------------------------------------------------------------------
echo "--- [11/11] btrfs scrub ---"
if command -v btrfs >/dev/null 2>&1 && mount | grep -q 'type btrfs'; then
  btrfs scrub start / >/dev/null 2>&1 && say "btrfs scrub started on /" || note "scrub may already be running or not permitted"
else note "/ not btrfs or btrfs tool absent — scrub skipped"; fi

# ---------------------------------------------------------------------------
# summary
# ---------------------------------------------------------------------------
echo
echo "=== ROOT FLEET APPLY DONE ==="
echo "Changes applied: $OK   Warnings/decisions: $WARN"
echo
echo "STILL NEEDS YOUR INPUT / ACTION:"
echo "  * root fsck — run from a live USB / reboot (cannot fsck mounted root)"
echo "  * arpwatch — enable or remove intentionally"
echo "  * component-resource-director — supply real miner unit names, then enable"
echo "  * push commits (session-log 2 ahead, zen-hardening 1 ahead) — GitHub auth broken"
echo "  * review living-sin-secrets/ before committing the moved Anthropic key"
echo "  * reboot for /boot/efi + sshd changes to take full effect"
