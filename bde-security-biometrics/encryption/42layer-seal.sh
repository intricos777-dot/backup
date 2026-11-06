#!/usr/bin/env bash
# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode, kilo) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode, kilo) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
#
# 42-Layer Encryption — SEAL
#
# Layer stack (42 total), applied outermost -> innermost:
#   Layers 22-42: punchcrypt x21 (ChaCha20 + HMAC-SHA256, HKDF-SHA256)
#   Layers 1-21:  quantum-enochian 21 (AES-256-GCM, 3 triads of 7)
#
# Seal order:   plaintext -> punchcrypt x21 -> quantum-enochian seal(21) -> ciphertext
# Unseal order: ciphertext -> quantum-enochian unseal(21) -> punchcrypt x21 -> plaintext
#
# Usage:
#   42layer-seal.sh --input <file|text>           # seal text or file
#   42layer-seal.sh --input-file <path>           # seal a file at rest
#   42layer-seal.sh --stdin                       # seal stdin
#   Output is written to --output or stdout as base64.
#
# Secrets:
#   QE_SECRET_FILE   — 0600 file for quantum-enochian (default: ~/.config/quantum-enochian/secret)
#   PUNCHCRYPT_PASSPHRASE — env var for punchcrypt passphrase (or set PUNCHCRYPT_ENV in conf)
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_DIR="$(dirname "$SCRIPT_DIR")"
CONF="$REPO_DIR/encryption/42layer.conf"
CONF_LOCAL="$REPO_DIR/encryption/42layer.conf.local"

# Load configuration
if [ -f "$CONF_LOCAL" ]; then
  # shellcheck source=/dev/null
  . "$CONF_LOCAL"
elif [ -f "$CONF" ]; then
  # shellcheck source=/dev/null
  . "$CONF"
fi

# Defaults after conf load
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
Usage: $0 [--input <text>] [--input-file <path>] [--stdin] --output <path|->
       $0 --help

42-Layer Encryption Seal (21 punchcrypt + 21 quantum-enochian = 42 layers)

Options:
  --input <text>        Seal this text directly
  --input-file <path>   Seal the contents of this file
  --stdin               Seal data from stdin
  --output <path>       Write ciphertext here (use - for stdout)
  --help                Show this help

Secret sources (required):
  QE_SECRET_FILE         0600 file for quantum-enochian
  $PUNCHCRYPT_ENV        Environment variable for punchcrypt passphrase
EOF
  exit 0
}

INPUT_TEXT=""
INPUT_FILE=""
USE_STDIN=0
OUTPUT=""

while [ $# -gt 0 ]; do
  case "$1" in
    --input) INPUT_TEXT="$2"; shift 2 ;;
    --input-file) INPUT_FILE="$2"; shift 2 ;;
    --stdin) USE_STDIN=1; shift ;;
    --output) OUTPUT="$2"; shift 2 ;;
    --help|-h) usage ;;
    *) echo "Unknown option: $1" >&2; usage ;;
  esac
done

# --- Validate backends ---
if [ ! -x "$PUNCHCRYPT_PYTHON" ]; then
  echo "ERROR: punchcrypt python not found at $PUNCHCRYPT_PYTHON" >&2
  echo "  Run: cd $PUNCHCRYPT_REPO && uv venv --python 3.13 .venv && uv pip install --python .venv/bin/python cryptography pytest" >&2
  exit 1
fi
if [ ! -f "$QUANTUM_ENOCHIAN_NODE" ]; then
  echo "ERROR: quantum-enochian CLI not found at $QUANTUM_ENOCHIAN_NODE" >&2
  exit 1
fi

# --- Validate secrets ---
if [ -z "${!PUNCHCRYPT_ENV:-}" ]; then
  echo "ERROR: $PUNCHCRYPT_ENV environment variable is not set" >&2
  echo "  Export it: export $PUNCHCRYPT_ENV=your-passphrase" >&2
  exit 1
fi
if [ ! -f "$QE_SECRET_FILE" ]; then
  echo "ERROR: quantum-enochian secret file not found: $QE_SECRET_FILE" >&2
  echo "  Create it: mkdir -p ~/.config/quantum-enochian && chmod 700 ~/.config/quantum-enochian" >&2
  echo "  umask 077 && head -c 48 /dev/urandom | base64 | tr -d '\\n' > $QE_SECRET_FILE" >&2
  echo "  chmod 600 $QE_SECRET_FILE" >&2
  exit 1
fi

# --- Read plaintext into a temp file ---
TMP_DIR=$(mktemp -d "$TMPDIR_BASE/42layer-seal.XXXXXX")
trap 'rm -rf "$TMP_DIR"' EXIT

PLAINTEXT_FILE="$TMP_DIR/plaintext"
if [ "$USE_STDIN" = "1" ]; then
  cat > "$PLAINTEXT_FILE"
elif [ -n "$INPUT_FILE" ]; then
  if [ ! -f "$INPUT_FILE" ]; then
    echo "ERROR: input file not found: $INPUT_FILE" >&2
    exit 1
  fi
  cp "$INPUT_FILE" "$PLAINTEXT_FILE"
elif [ -n "$INPUT_TEXT" ]; then
  printf '%s' "$INPUT_TEXT" > "$PLAINTEXT_FILE"
else
  echo "ERROR: no input specified (--input, --input-file, or --stdin)" >&2
  exit 1
fi

# --- Phase 1: punchcrypt x21 (outer layers 22-42) ---
echo "[42layer-seal] Applying punchcrypt x$PC_LAYERS..." >&2
PC_CURRENT="$PLAINTEXT_FILE"
for i in $(seq 1 "$PC_LAYERS"); do
  PC_OUT="$TMP_DIR/pc-$i.json"
  "$PUNCHCRYPT_PYTHON" -m punchcrypt encode "$PC_CURRENT" -o "$PC_OUT" -e "$PUNCHCRYPT_ENV" >/dev/null
  PC_CURRENT="$PC_OUT"
  echo "[42layer-seal]   punchcrypt layer $i/$PC_LAYERS done" >&2
done

# --- Phase 2: quantum-enochian seal (inner layers 1-21) ---
echo "[42layer-seal] Applying quantum-enochian x$QE_LAYERS..." >&2
QE_INPUT_FILE="$TMP_DIR/qe-input.txt"
cp "$PC_CURRENT" "$QE_INPUT_FILE"

QE_OUT="$TMP_DIR/final.sealed"
HOME_BACKUP="$HOME"
export HOME="$TMP_DIR/home"
mkdir -p "$HOME/.quantum-enochian-layered/sealed" "$HOME/.quantum-enochian-layered/keys"
chmod 700 "$HOME/.quantum-enochian-layered" "$HOME/.quantum-enochian-layered/sealed" "$HOME/.quantum-enochian-layered/keys"

node "$QUANTUM_ENOCHIAN_NODE" seal \
  --input-file "$QE_INPUT_FILE" \
  --secret-file "$QE_SECRET_FILE" \
  --context "$QE_CONTEXT" \
  --out "$QE_OUT" >/dev/null

export HOME="$HOME_BACKUP"

# --- Output ---
if [ "$OUTPUT" = "-" ] || [ -z "$OUTPUT" ]; then
  cat "$QE_OUT"
else
  cp "$QE_OUT" "$OUTPUT"
  echo "[42layer-seal] Wrote 42-layer ciphertext to $OUTPUT" >&2
fi
