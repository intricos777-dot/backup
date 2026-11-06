#!/usr/bin/env bash
# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
# Create a working Python environment for BDE Security Biometrics.
#
# Replaces the vendored .venv/ that used to be committed to this repository.
# Third-party code is fetched from PyPI at install time and is never stored in
# this repo, so no other coder's source ends up in our history.
set -euo pipefail

REPO_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
VENV_DIR="$REPO_DIR/.venv"
REQUIREMENTS="$REPO_DIR/requirements.txt"

if [ ! -f "$REQUIREMENTS" ]; then
  echo "ERROR: requirements.txt not found at $REQUIREMENTS" >&2
  exit 1
fi

# The old venv was built against a Python that no longer exists on this host
# (/home/livings/.local/share/uv/...), so it could never run. Pick an interpreter
# that actually exists, preferring 3.11 to match the original.
pick_python() {
  for c in python3.11 python3 python; do
    if command -v "$c" >/dev/null 2>&1; then
      if "$c" -c 'import sys; raise SystemExit(0 if sys.version_info[:2] >= (3, 11) else 1)' 2>/dev/null; then
        echo "$c"
        return 0
      fi
    fi
  done
  return 1
}

if ! PY="$(pick_python)"; then
  echo "ERROR: need Python >= 3.11 on PATH (tried python3.11, python3, python)." >&2
  exit 1
fi

# A pre-existing venv from the vendored era will point at a dead interpreter.
if [ -e "$VENV_DIR" ] && [ ! -x "$VENV_DIR/bin/python" ]; then
  echo "[*] Removing unusable venv from the vendored era..."
  rm -rf "$VENV_DIR"
fi

if [ ! -x "$VENV_DIR/bin/python" ]; then
  echo "[*] Creating venv with $($PY --version) at $VENV_DIR"
  "$PY" -m venv "$VENV_DIR"
else
  echo "[*] Reusing existing venv at $VENV_DIR"
fi

echo "[*] Installing dependencies from requirements.txt..."
"$VENV_DIR/bin/python" -m pip install --upgrade pip >/dev/null
"$VENV_DIR/bin/python" -m pip install -r "$REQUIREMENTS"

echo "[*] Verifying imports..."
"$VENV_DIR/bin/python" - <<'PYEOF'
import sys
missing = []
for mod in ("numpy", "sounddevice"):
    try:
        m = __import__(mod)
        print(f"    ok  {mod} {getattr(m, '__version__', '?')}")
    except Exception as exc:
        missing.append(f"{mod}: {exc}")

if missing:
    print("\nERROR: could not import:", file=sys.stderr)
    for m in missing:
        print(f"  {m}", file=sys.stderr)
    if any("sounddevice" in m for m in missing):
        print("\n  sounddevice needs PortAudio:  sudo pacman -S portaudio", file=sys.stderr)
    raise SystemExit(1)
PYEOF

echo ""
echo "Environment ready: $VENV_DIR/bin/python"
