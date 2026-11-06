#!/usr/bin/env bash
# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode, kilo) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode, kilo) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
#
# 42-Layer Encryption — UNSEAL
#
# Reverse of 42layer-seal.sh:
#   ciphertext -> quantum-enochian unseal(21) -> punchcrypt x21 -> plaintext
#
# Usage:
#   42layer-unseal.sh --input <sealed-file> [--output <path|->] [--stdin]
#
# Secrets:
#   QE_SECRET_FILE   — 0600 file for quantum-enochian
#   PUNCHCRYPT_PASSPHRASE — env var for punchcrypt passphrase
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

PUNCHCRYPT_REPO="${PUNCHCRYPT_REPO:-/home/livingsin/repos/punchcrypt}"
PUNCHCRYPT_PYTHON="${PUNCHCRYPT_PYTHON:-$PUNCHCRYPT_REPO/.venv/bin/python}"
QUANTUM_ENOCHIAN_REPO="${QUANTUM_ENOCHIAN_REPO:-/home/livingsin/repos/quantum-enochian}"
QUANTUM_ENOCHIAN_NODE="${QUANTUM_ENOCHIAN_NODE:-$QUANTUM_ENOCHIAN_REPO/src/layered-cli.js}"
QE_SECRET_FILE="${QE_SECRET_FILE:-$HOME/.config/quantum-enochian/secret}"
PUNCHCRYPT_ENV="${PUNCHCRYPT_ENV:-PUNCHCRYPT_PASSPHRASE}"
QE_LAYERS="${QE_LAYERS:-21}"
PC_LAYERS="${PC_LAYERS:-21}"
QE_CONTEXT="${QE_CONTEXT:-bde-42layer-system}"
TMPDIR_BASE="${TMPDIR_BASE:-/tmp}"

usage() {
  cat <<EOF
Usage: $0 --input <sealed-file> [--output <path|->] [--stdin]
       $0 --help

42-Layer Encryption Unseal (21 quantum-enochian + 21 punchcrypt = 42 layers)

Options:
  --input <path>        Read ciphertext from this file
  --stdin               Read ciphertext from stdin
  --output <path>       Write plaintext here (use - for stdout)
  --help                Show this help
EOF
  exit 0
}

INPUT_FILE=""
USE_STDIN=0
OUTPUT=""

while [ $# -gt 0 ]; do
  case "$1" in
    --input) INPUT_FILE="$2"; shift 2 ;;
    --stdin) USE_STDIN=1; shift ;;
    --output) OUTPUT="$2"; shift 2 ;;
    --help|-h) usage ;;
    *) echo "Unknown option: $1" >&2; exit 1 ;;
  esac
done

# --- Validate backends ---
if [ ! -x "$PUNCHCRYPT_PYTHON" ]; then
  echo "ERROR: punchcrypt python not found at $PUNCHCRYPT_PYTHON" >&2
  exit 1
fi
if [ ! -f "$QUANTUM_ENOCHIAN_NODE" ]; then
  echo "ERROR: quantum-enochian CLI not found at $QUANTUM_ENOCHIAN_NODE" >&2
  exit 1
fi

# --- Validate secrets ---
if [ -z "${!PUNCHCRYPT_ENV:-}" ]; then
  echo "ERROR: $PUNCHCRYPT_ENV environment variable is not set" >&2
  exit 1
fi
if [ ! -f "$QE_SECRET_FILE" ]; then
  echo "ERROR: quantum-enochian secret file not found: $QE_SECRET_FILE" >&2
  exit 1
fi

# --- Read ciphertext ---
TMP_DIR=$(mktemp -d "$TMPDIR_BASE/42layer-unseal.XXXXXX")
trap 'rm -rf "$TMP_DIR"' EXIT

CIPHERTEXT_FILE="$TMP_DIR/ciphertext"
if [ "$USE_STDIN" = "1" ]; then
  cat > "$CIPHERTEXT_FILE"
elif [ -n "$INPUT_FILE" ]; then
  if [ ! -f "$INPUT_FILE" ]; then
    echo "ERROR: input file not found: $INPUT_FILE" >&2
    exit 1
  fi
  cp "$INPUT_FILE" "$CIPHERTEXT_FILE"
else
  echo "ERROR: no input specified (--input or --stdin)" >&2
  exit 1
fi

# --- Phase 1: quantum-enochian unseal (inner layers 1-21) ---
echo "[42layer-unseal] Applying quantum-enochian x$QE_LAYERS..." >&2
QE_OUT="$TMP_DIR/qe-unsealed.txt"
HOME_BACKUP="$HOME"
export HOME="$TMP_DIR/home"
mkdir -p "$HOME/.quantum-enochian-layered/sealed" "$HOME/.quantum-enochian-layered/keys"
chmod 700 "$HOME/.quantum-enochian-layered" "$HOME/.quantum-enochian-layered/sealed" "$HOME/.quantum-enochian-layered/keys"

node "$QUANTUM_ENOCHIAN_NODE" unseal \
  --input-file "$CIPHERTEXT_FILE" \
  --secret-file "$QE_SECRET_FILE" \
  --context "$QE_CONTEXT" \
  --out "$QE_OUT" >/dev/null

export HOME="$HOME_BACKUP"

# --- Phase 2: punchcrypt x21 (outer layers 22-42) ---
echo "[42layer-unseal] Applying punchcrypt x$PC_LAYERS..." >&2
PC_CURRENT="$QE_OUT"
for i in $(seq 1 "$PC_LAYERS"); do
  PC_OUT="$TMP_DIR/pc-unseal-$i.bin"
  "$PUNCHCRYPT_PYTHON" -m punchcrypt decode "$PC_CURRENT" -o "$PC_OUT" -e "$PUNCHCRYPT_ENV" >/dev/null
  PC_CURRENT="$PC_OUT"
  echo "[42layer-unseal]   punchcrypt layer $i/$PC_LAYERS done" >&2
done

# --- Output ---
if [ "$OUTPUT" = "-" ] || [ -z "$OUTPUT" ]; then
  cat "$PC_CURRENT"
else
  cp "$PC_CURRENT" "$OUTPUT"
  echo "[42layer-unseal] Wrote plaintext to $OUTPUT" >&2
fi
