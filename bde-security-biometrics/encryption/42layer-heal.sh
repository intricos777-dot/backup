#!/usr/bin/env bash
# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode, kilo) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode, kilo) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
#
# 42-Layer Encryption — SELF-HEALING WRAPPER
#
# Checks the health of the entire 42-layer encryption stack and auto-fixes
# what it can:
#   - punchcrypt venv + module importable?
#   - quantum-enochian CLI + modules syntactically valid?
#   - Secret files present with 0600 permissions?
#   - Round-trip seal/unseal test against live secrets?
#   - Layer count = 42?
#
# Usage:
#   42layer-heal.sh --check      # report only (exit 0 = healthy, 1 = issues)
#   42layer-heal.sh --fix        # auto-fix what it can
#   42layer-heal.sh --watch      # continuous watch (fixes every 60s)
#   42layer-heal.sh --verbose    # verbose logging
#
# Designed for root crontab:  */5 * * * * /path/to/42layer-heal.sh --fix
set -uo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_DIR="$(dirname "$SCRIPT_DIR")"
CONF="$REPO_DIR/encryption/42layer.conf"
CONF_LOCAL="$REPO_DIR/encryption/42layer.conf.local"

if [ -f "$CONF_LOCAL" ]; then
  . "$CONF_LOCAL"
elif [ -f "$CONF" ]; then
  . "$CONF"
fi

MODE="${1:---check}"
VERBOSE="${2:-}"
FIX_MODE=0
WATCH_MODE=0

case "$MODE" in
  --check) FIX_MODE=0 ;;
  --fix)   FIX_MODE=1 ;;
  --watch) WATCH_MODE=1; FIX_MODE=1 ;;
  *) echo "Usage: $0 [--check|--fix|--watch] [--verbose]"; exit 2 ;;
esac

[ "$VERBOSE" = "--verbose" ] && VERBOSE=1 || VERBOSE=0

log()   { [ "$VERBOSE" = "1" ] && echo "[42layer-heal] $*"; }
warn()  { echo "[42layer-heal WARN] $*"; }
err()   { echo "[42layer-heal ERR] $*"; }
ok()    { [ "$VERBOSE" = "1" ] && echo "[42layer-heal OK] $*"; }

ISSUES=0
FIXED=0

issue() { ISSUES=$((ISSUES + 1)); warn "$*"; }
fixed() { FIXED=$((FIXED + 1)); ok "fixed: $*"; }

need_root() {
  [ "$(id -u)" -ne 0 ] && { err "requires root (use sudo)"; return 1; } || return 0
}

install_file() {
  local src="$1" dest="$2" mode="$3"
  [ ! -f "$src" ] && { err "source missing: $src"; return 1; }
  if [ "$FIX_MODE" = "1" ]; then
    need_root || return 1
    install -Dm"$mode" "$src" "$dest" && fixed "installed $dest" || err "failed: $dest"
  else
    [ ! -f "$dest" ] && issue "missing: $dest"
  fi
}

# --- Checks ---

check_punchcrypt() {
  log "checking punchcrypt..."
  local py="$PUNCHCRYPT_PYTHON"
  if [ ! -x "$py" ]; then
    issue "punchcrypt python missing: $py"
    return
  fi
  if ! "$py" -c "from punchcrypt import cipher; print('punchcrypt cipher OK')" 2>/dev/null; then
    issue "punchcrypt module import failed"
    if [ "$FIX_MODE" = "1" ]; then
      need_root || return
      (cd "$PUNCHCRYPT_REPO" && uv pip install --python "$py" cryptography pytest >/dev/null 2>&1) && fixed "reinstalled punchcrypt deps" || err "could not fix punchcrypt deps"
    fi
    return
  fi
  ok "punchcrypt module importable"
}

check_quantum_enochian() {
  log "checking quantum-enochian..."
  local cli="$QUANTUM_ENOCHIAN_NODE"
  if [ ! -f "$cli" ]; then
    issue "quantum-enochian CLI missing: $cli"
    return
  fi
  if ! node --check "$cli" 2>/dev/null; then
    issue "quantum-enochian CLI syntax error"
    return
  fi
  if ! node --check "$QUANTUM_ENOCHIAN_REPO/src/layered-enochian.js" 2>/dev/null; then
    issue "quantum-enochian layered-enochian.js syntax error"
    return
  fi
  if ! node --check "$QUANTUM_ENOCHIAN_REPO/src/secret.js" 2>/dev/null; then
    issue "quantum-enochian secret.js syntax error"
    return
  fi
  ok "quantum-enochian CLI + modules valid"

  local layers
  layers=$(node -e "import('$QUANTUM_ENOCHIAN_REPO/src/layered-enochian.js').then(m=>console.log(m.LAYER_NAMES.length))" 2>/dev/null) || layers="?"
  if [ "$layers" != "21" ]; then
    issue "quantum-enochian layer count is $layers, expected 21"
  else
    ok "quantum-enochian 21 layers confirmed"
  fi
}

check_secrets() {
  log "checking secret files..."
  local qe_file="$QE_SECRET_FILE"
  if [ ! -f "$qe_file" ]; then
    issue "quantum-enochian secret missing: $qe_file"
    if [ "$FIX_MODE" = "1" ]; then
      need_root || return
      mkdir -p "$(dirname "$qe_file")" 2>/dev/null || true
      if head -c 48 /dev/urandom | base64 | tr -d '\n' > "$qe_file" 2>/dev/null; then
        chmod 600 "$qe_file"
        fixed "generated quantum-enochian secret at $qe_file"
      else
        err "could not generate secret at $qe_file"
      fi
    fi
    return
  fi
  local mode
  mode=$(stat -c '%a' "$qe_file" 2>/dev/null || echo "???")
  if [ "$mode" != "600" ]; then
    issue "quantum-enochian secret is $mode, should be 600"
    if [ "$FIX_MODE" = "1" ]; then
      need_root || return
      chmod 600 "$qe_file" && fixed "chmod 600 $qe_file"
    fi
  else
    ok "quantum-enochian secret 0600"
  fi

  if [ -z "${!PUNCHCRYPT_ENV:-}" ]; then
    issue "$PUNCHCRYPT_ENV not set (punchcrypt passphrase)"
  else
    ok "$PUNCHCRYPT_ENV set"
  fi
}

check_roundtrip() {
  log "running 42-layer round-trip test..."
  local probe
  probe="42layer-patrol-$(date +%s)"
  local tmpdir
  tmpdir=$(mktemp -d /tmp/42layer-heal-rt.XXXXXX)
  trap 'rm -rf "$tmpdir"' RETURN

  printf '%s' "$probe" > "$tmpdir/probe.txt"

  # Seal
  if ! "$SCRIPT_DIR/42layer-seal.sh" --input-file "$tmpdir/probe.txt" --output "$tmpdir/sealed.42" >/dev/null 2>&1; then
    issue "42-layer seal round-trip FAILED"
    return
  fi
  ok "42-layer seal succeeded"

  # Unseal
  if ! "$SCRIPT_DIR/42layer-unseal.sh" --input "$tmpdir/sealed.42" --output "$tmpdir/unsealed.txt" >/dev/null 2>&1; then
    issue "42-layer unseal round-trip FAILED"
    return
  fi

  local recovered
  recovered=$(cat "$tmpdir/unsealed.txt")
  if [ "$recovered" != "$probe" ]; then
    issue "42-layer round-trip mismatch (got '$recovered', expected '$probe')"
  else
    ok "42-layer round-trip verified ($QE_LAYERS QE + $PC_LAYERS PC = $((QE_LAYERS + PC_LAYERS)) layers)"
  fi
}

check_layer_count() {
  log "verifying total layer count..."
  local total
  total=$((QE_LAYERS + PC_LAYERS))
  if [ "$total" -ne 42 ]; then
    issue "total layers = $total, expected 42 (adjust QE_LAYERS/PC_LAYERS in conf)"
  else
    ok "42 layers configured ($QE_LAYERS QE + $PC_LAYERS PC)"
  fi
}

run_once() {
  echo "=== 42-Layer Encryption Self-Heal Check ==="
  check_punchcrypt
  check_quantum_enochian
  check_secrets
  check_layer_count
  check_roundtrip
  echo "================================"
  echo "Issues: $ISSUES  Fixed: $FIXED"
  if [ "$ISSUES" -gt 0 ] && [ "$FIX_MODE" = "0" ]; then
    return 1
  fi
  return 0
}

if [ "$WATCH_MODE" = "1" ]; then
  echo "42-layer self-heal watch mode (Ctrl-C to stop)..."
  while true; do
    run_once >/dev/null 2>&1
    sleep 60
  done
else
  run_once
  exit $?
fi
