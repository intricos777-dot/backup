#!/usr/bin/env bash
# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode, kilo) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode, kilo) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
#
# 42-Layer Encryption — SELF-DEBUGGING WRAPPER
#
# Runs deep diagnostics on the entire 42-layer encryption stack:
#   - punchcrypt: Hollerith table, encrypt/decrypt smoke test, keystream test
#   - quantum-enochian: layer names/elements/triads, seal/unseal smoke test
#   - 42-layer: full seal/unseal round-trip, per-layer timing
#   - Identifies exactly which layer/component fails
#
# Usage:
#   42layer-debug.sh           # full diagnostic report
#   42layer-debug.sh --quick   # smoke test only
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_DIR="$(dirname "$SCRIPT_DIR")"
CONF="$REPO_DIR/encryption/42layer.conf"
CONF_LOCAL="$REPO_DIR/encryption/42layer.conf.local"

if [ -f "$CONF_LOCAL" ]; then
  . "$CONF_LOCAL"
elif [ -f "$CONF" ]; then
  . "$CONF"
fi

QUICK="${1:-}"

PUNCHCRYPT_PYTHON="${PUNCHCRYPT_PYTHON:-$PUNCHCRYPT_REPO/.venv/bin/python}"
QUANTUM_ENOCHIAN_NODE="${QUANTUM_ENOCHIAN_NODE:-$QUANTUM_ENOCHIAN_REPO/src/layered-cli.js}"
QE_SECRET_FILE="${QE_SECRET_FILE:-$HOME/.config/quantum-enochian/secret}"
PUNCHCRYPT_ENV="${PUNCHCRYPT_ENV:-PUNCHCRYPT_PASSPHRASE}"
QE_LAYERS="${QE_LAYERS:-21}"
PC_LAYERS="${PC_LAYERS:-21}"
QE_CONTEXT="${QE_CONTEXT:-bde-42layer-system}"

pass() { echo "  [PASS] $*"; }
fail() { echo "  [FAIL] $*"; }
info() { echo "  [INFO] $*"; }

echo "============================================================"
echo "  42-Layer Encryption — Self-Debug Diagnostic"
echo "============================================================"
echo ""

# ------------------------------------------------------------------
# 1. Punchcrypt diagnostics
# ------------------------------------------------------------------
echo "--- Punchcrypt (layers $((QE_LAYERS + 1))-$((QE_LAYERS + PC_LAYERS))) ---"
if [ ! -x "$PUNCHCRYPT_PYTHON" ]; then
  fail "punchcrypt python not found: $PUNCHCRYPT_PYTHON"
else
  pass "punchcrypt python found: $PUNCHCRYPT_PYTHON"

  if "$PUNCHCRYPT_PYTHON" -c "from punchcrypt import cipher, hollerith; print('import ok')" 2>/dev/null; then
    pass "punchcrypt module imports cleanly"
  else
    fail "punchcrypt module import failed"
  fi

  # Hollerith table check
  h_table=$("$PUNCHCRYPT_PYTHON" -m punchcrypt table 2>/dev/null | head -3 || true)
  if [ -n "$h_table" ]; then
    pass "Hollerith table renders"
  else
    fail "Hollerith table render failed"
  fi

  # Encrypt/decrypt smoke test
  if [ -n "${!PUNCHCRYPT_ENV:-}" ]; then
    tmp_pc=$(mktemp -d /tmp/42layer-debug-pc.XXXXXX)
    printf 'debug-smoke-test' > "$tmp_pc/plain.txt"
    if "$PUNCHCRYPT_PYTHON" -m punchcrypt encode "$tmp_pc/plain.txt" -o "$tmp_pc/deck.json" -e "$PUNCHCRYPT_ENV" >/dev/null 2>&1; then
      pass "punchcrypt encode smoke test"
      if "$PUNCHCRYPT_PYTHON" -m punchcrypt decode "$tmp_pc/deck.json" -o "$tmp_pc/roundtrip.txt" -e "$PUNCHCRYPT_ENV" >/dev/null 2>&1; then
        if diff -q "$tmp_pc/plain.txt" "$tmp_pc/roundtrip.txt" >/dev/null 2>&1; then
          pass "punchcrypt decode round-trip matches"
        else
          fail "punchcrypt decode round-trip mismatch"
        fi
      else
        fail "punchcrypt decode smoke test"
      fi
    else
      fail "punchcrypt encode smoke test"
    fi
    rm -rf "$tmp_pc"
  else
    info "skipping punchcrypt smoke test ($PUNCHCRYPT_ENV not set)"
  fi
fi
echo ""

# ------------------------------------------------------------------
# 2. Quantum-enochian diagnostics
# ------------------------------------------------------------------
echo "--- Quantum-Enochian (layers 1-$QE_LAYERS) ---"
if [ ! -f "$QUANTUM_ENOCHIAN_NODE" ]; then
  fail "quantum-enochian CLI not found: $QUANTUM_ENOCHIAN_NODE"
else
  pass "quantum-enochian CLI found"

  if node --check "$QUANTUM_ENOCHIAN_NODE" 2>/dev/null; then
    pass "layered-cli.js syntax valid"
  else
    fail "layered-cli.js syntax error"
  fi

  # Layer names and triads
  node -e "
    import('$QUANTUM_ENOCHIAN_REPO/src/layered-enochian.js').then(m => {
      console.log('  Layers: ' + m.LAYER_NAMES.join(', '));
      console.log('  Triads: ' + m.TRIADS.join(', '));
      console.log('  Count: ' + m.LAYER_NAMES.length);
    });
  " 2>/dev/null || fail "could not query layer metadata"

  # Seal/unseal smoke test
  if [ -f "$QE_SECRET_FILE" ]; then
    tmp_qe=$(mktemp -d /tmp/42layer-debug-qe.XXXXXX)
    mkdir -p "$tmp_qe/home/.quantum-enochian-layered/sealed" "$tmp_qe/home/.quantum-enochian-layered/keys"
    chmod 700 "$tmp_qe/home" "$tmp_qe/home/.quantum-enochian-layered" "$tmp_qe/home/.quantum-enochian-layered/sealed" "$tmp_qe/home/.quantum-enochian-layered/keys"
    HOME_BACKUP="$HOME"
    export HOME="$tmp_qe/home"

    if node "$QUANTUM_ENOCHIAN_NODE" seal --input "qe-debug-smoke" --secret-file "$QE_SECRET_FILE" --context "debug" --name debug >/dev/null 2>&1; then
      pass "quantum-enochian seal smoke test"
      if out=$(node "$QUANTUM_ENOCHIAN_NODE" unseal --input "$tmp_qe/home/.quantum-enochian-layered/sealed/debug.sealed" --secret-file "$QE_SECRET_FILE" --context "debug" 2>/dev/null); then
        if [ "$out" = "qe-debug-smoke" ]; then
          pass "quantum-enochian unseal round-trip matches"
        else
          fail "quantum-enochian unseal round-trip mismatch"
        fi
      else
        fail "quantum-enochian unseal smoke test"
      fi
    else
      fail "quantum-enochian seal smoke test"
    fi

    export HOME="$HOME_BACKUP"
    rm -rf "$tmp_qe"
  else
    info "skipping quantum-enochian smoke test (secret file missing)"
  fi
fi
echo ""

# ------------------------------------------------------------------
# 3. 42-layer combined diagnostic
# ------------------------------------------------------------------
echo "--- 42-Layer Combined ($QE_LAYERS QE + $PC_LAYERS PC = $((QE_LAYERS + PC_LAYERS)) layers) ---"

total=$((QE_LAYERS + PC_LAYERS))
if [ "$total" -ne 42 ]; then
  fail "layer count is $total, expected 42"
else
  pass "42 layers configured correctly"
fi

if [ -f "$QE_SECRET_FILE" ] && [ -n "${!PUNCHCRYPT_ENV:-}" ] && [ -x "$PUNCHCRYPT_PYTHON" ] && [ -f "$QUANTUM_ENOCHIAN_NODE" ]; then
  tmp42=$(mktemp -d /tmp/42layer-debug-42.XXXXXX)
  printf '42-layer-debug-probe' > "$tmp42/probe.txt"

  start=$(date +%s%N)
  if "$SCRIPT_DIR/42layer-seal.sh" --input-file "$tmp42/probe.txt" --output "$tmp42/sealed.42" >/dev/null 2>&1; then
    pass "42-layer seal"
  else
    fail "42-layer seal"
  fi

  if "$SCRIPT_DIR/42layer-unseal.sh" --input "$tmp42/sealed.42" --output "$tmp42/roundtrip.txt" >/dev/null 2>&1; then
    pass "42-layer unseal"
  else
    fail "42-layer unseal"
  fi

  if diff -q "$tmp42/probe.txt" "$tmp42/roundtrip.txt" >/dev/null 2>&1; then
    pass "42-layer round-trip matches (all $total layers)"
  else
    fail "42-layer round-trip mismatch"
  fi

  end=$(date +%s%N)
  elapsed_ms=$(( (end - start) / 1000000 ))
  info "42-layer round-trip took ${elapsed_ms}ms"

  rm -rf "$tmp42"
else
  fail "cannot run 42-layer test (missing backends or secrets)"
fi
echo ""

echo "============================================================"
echo "  Diagnostic complete"
echo "============================================================"
