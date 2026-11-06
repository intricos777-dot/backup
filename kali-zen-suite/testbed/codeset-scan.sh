#!/bin/bash
# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
set -euo pipefail
REPORT_DIR="${1:-$HOME/Projects/kali-zen-suite/testbed/reports}"
mkdir -p "$REPORT_DIR"
TS=$(date -u +"%Y%m%dT%H%M%SZ")
REPORT="$REPORT_DIR/codeset-scan-$TS.txt"
cd ~/Projects/kali-zen-suite

{
  echo "=== Codeset Bug/0day Wrapper Scan ==="
  echo "Date: $(date -u)"
  echo "Repo: $PWD"
  echo ""
  echo "[1] Git status"
  git status --short || true
  echo ""
  echo "[2] Secret scan"
  if command -v gitleaks >/dev/null 2>&1; then
    gitleaks detect --no-git --source . -f json 2>/dev/null || true
  else
    grep -RInE "(AKIA[0-9A-Z]{16}|AIza[0-9A-Za-z\-_]{35}|ghp_[A-Za-z0-9_]{36}|sk_live_[0-9a-zA-Z]{24,}|xox[baprs]-[0-9a-zA-Z-]+|-----BEGIN (RSA|EC|OPENSSH|PGP) PRIVATE KEY-----)" . 2>/dev/null || true
  fi
  echo ""
  echo "[3] Patch diff since last release tag"
  LAST=$(git describe --tags --abbrev=0 2>/dev/null || git rev-parse --short HEAD~1)
  git diff --stat "$LAST"..HEAD || true
  echo ""
  echo "[4] Known vulnerability patterns"
  grep -RInE "(shell=True|subprocess\.(call|run|Popen)\(|exec\(|eval\(|os\.system\(|pickle\.loads\(|yaml\.load\(|render_template_string\(|f\"SELECT|f'SELECT)" toolsets testbed 2>/dev/null || true
  echo ""
  echo "[5] Dependency drift"
  if [ -f requirements.txt ]; then echo "requirements.txt:"; cat requirements.txt; fi
  if [ -f vuln-app/requirements.txt ]; then echo "vuln-app/requirements.txt:"; cat vuln-app/requirements.txt; fi
  echo ""
  echo "=== End ==="
} | tee "$REPORT"

echo "report:$REPORT"
