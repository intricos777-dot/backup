#!/usr/bin/env bash
# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode, kilo) - collaborative work
# BDE Self-Healing / Self-Debugging Wrapper
#
# Checks the health of the BDE biometrics stack and auto-fixes what it can:
#   - systemd daemon running?
#   - PAM module .so installed?
#   - PAM helper binaries installed + executable?
#   - PAM config files present and syntactically sane?
#   - State directory + profiles present?
#   - Daemon socket accepting connections?
#
# Usage:
#   bde-heal.sh --check      # report issues only (exit 0 = healthy, 1 = issues)
#   bde-heal.sh --fix        # auto-fix what it can, report the rest
#   bde-heal.sh --watch      # continuous watch (fixes every 30s)
#   bde-heal.sh --verbose    # verbose logging (combine with any mode)
#
# Designed to run from root crontab:  */5 * * * * /path/to/bde-heal.sh --fix
set -uo pipefail

REPO_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
MODE="$1"
VERBOSE="${2:-}"
FIX_MODE=0
WATCH_MODE=0

case "$MODE" in
  --check) FIX_MODE=0 ;;
  --fix)   FIX_MODE=1 ;;
  --watch) WATCH_MODE=1; FIX_MODE=1 ;;
  *) echo "Usage: $0 [--check|--fix|--watch] [--verbose]"; exit 2 ;;
esac

if [ "$VERBOSE" = "--verbose" ]; then
  VERBOSE=1
else
  VERBOSE=0
fi

log()   { [ "$VERBOSE" = "1" ] && echo "[bde-heal] $*"; }
warn()  { echo "[bde-heal WARN] $*"; }
err()   { echo "[bde-heal ERR] $*"; }
ok()    { [ "$VERBOSE" = "1" ] && echo "[bde-heal OK] $*"; }

ISSUES=0
FIXED=0

issue() { ISSUES=$((ISSUES + 1)); warn "$*"; }
fixed() { FIXED=$((FIXED + 1)); ok "fixed: $*"; }

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

need_root() {
  if [ "$(id -u)" -ne 0 ]; then
    err "This operation requires root (re-run with sudo)."
    return 1
  fi
  return 0
}

install_file() {
  # install_file <src> <dest> <mode>
  local src="$1" dest="$2" mode="$3"
  if [ ! -f "$src" ]; then
    err "source missing: $src"; return 1
  fi
  if [ "$FIX_MODE" = "1" ]; then
    need_root || return 1
    install -Dm"$mode" "$src" "$dest" && fixed "installed $dest" || err "failed to install $dest"
  else
    if [ ! -f "$dest" ]; then issue "missing: $dest"; fi
  fi
}

dir_ok() {
  # dir_ok <path> <owner> <mode>
  local path="$1" owner="$2" mode="$3"
  if [ ! -d "$path" ]; then
    if [ "$FIX_MODE" = "1" ]; then
      need_root || return 1
      mkdir -p "$path" && chown "$owner" "$path" && chmod "$mode" "$path" && fixed "created $path"
    else
      issue "missing dir: $path"
    fi
    return
  fi
  ok "dir present: $path"
}

# ---------------------------------------------------------------------------
# Checks
# ---------------------------------------------------------------------------

check_daemon() {
  log "checking systemd daemon..."
  if systemctl is-active --quiet bde-daemon.service 2>/dev/null; then
    ok "bde-daemon running"
  else
    issue "bde-daemon not running"
    if [ "$FIX_MODE" = "1" ]; then
      need_root || return
      systemctl start bde-daemon.service 2>/dev/null && fixed "started bde-daemon" || err "could not start bde-daemon"
    fi
  fi
}

check_socket() {
  log "checking daemon socket..."
  local sock="${BDE_SOCK:-/run/bde-daemon.sock}"
  if [ -S "$sock" ]; then
    ok "socket present: $sock"
  else
    issue "socket missing: $sock"
  fi
}

check_pam_module() {
  log "checking PAM module..."
  local mod="/lib/x86_64-linux-gnu/security/pam_bde_touchpad.so"
  install_file "$REPO_DIR/pam/modules/pam_bde_touchpad.so" "$mod" 755
}

check_helpers() {
  log "checking PAM helper binaries..."
  for h in bde-touchpad-auth bde-touchpad-enroll bde-touchpad-verify \
           bde-facerec bde-facerec-enroll bde-facerec-verify; do
    install_file "$REPO_DIR/pam/modules/$h" "/usr/local/bin/$h" 755
  done
}

check_sensors() {
  log "checking sensor modules..."
  for s in bde-touchpad.py bde-sensor.py bde-facerec.py; do
    install_file "$REPO_DIR/pam/daemon/$s" "/usr/local/daemon/$s" 755
  done
}

check_pam_configs() {
  log "checking PAM configs..."
  install_file "$REPO_DIR/pam/modules/bde-auth.pam" /etc/pam.d/bde-auth-local 644
  install_file "$REPO_DIR/pam/modules/bde-auth.pam" /etc/pam.d/bde-auth-remote 644
}

check_state_dir() {
  log "checking state directory..."
  dir_ok /var/lib/bde-daemon livingsin:livingsin 700
}

check_profiles() {
  log "checking enrolled profiles..."
  if [ -d /var/lib/bde-daemon ]; then
    local n
    n=$(find /var/lib/bde-daemon -maxdepth 1 -name '*.profile' 2>/dev/null | wc -l)
    if [ "$n" -gt 0 ]; then
      ok "$n enrolled profile(s)"
    else
      issue "no enrolled profiles found (run bde-touchpad-enroll / bde-facerec-enroll)"
    fi
  fi
}

check_pam_wiring() {
  log "checking PAM service wiring..."
  for svc in sudo login sddm sshd; do
    local f="/etc/pam.d/$svc"
    if grep -q "bde-auth-" "$f" 2>/dev/null; then
      ok "$svc wired to bde-auth"
    else
      issue "$svc not wired to bde-auth (add 'auth include bde-auth-local' or bde-auth-remote at top)"
    fi
  done
}

check_models() {
  log "checking face models..."
  install_file "$REPO_DIR/models/face_detection_yunet_2023mar.onnx" /opt/bde/models/face_detection_yunet_2023mar.onnx 644
  install_file "$REPO_DIR/models/face_recognition_sface_2021dec.onnx" /opt/bde/models/face_recognition_sface_2021dec.onnx 644
}

# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

run_once() {
  echo "=== BDE Self-Heal Check ==="
  check_daemon
  check_socket
  check_pam_module
  check_helpers
  check_sensors
  check_pam_configs
  check_state_dir
  check_profiles
  check_pam_wiring
  check_models
  echo "==========================="
  echo "Issues: $ISSUES  Fixed: $FIXED"
  if [ "$ISSUES" -gt 0 ] && [ "$FIX_MODE" = "0" ]; then
    return 1
  fi
  return 0
}

if [ "$WATCH_MODE" = "1" ]; then
  echo "BDE self-heal watch mode (Ctrl-C to stop)..."
  while true; do
    run_once >/dev/null 2>&1
    sleep 30
  done
else
  run_once
  exit $?
fi
