#!/usr/bin/env bash
# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
set -euo pipefail
REPORT="/home/sin/Projects/code-theft-evidence/evidence/deep-scan-$(date +%Y%m%d-%H%M).md"
mkdir -p /home/sin/Projects/code-theft-evidence/evidence
{
  echo "# Hourly BDE Deep Scan"
  echo "Time: $(date -u +%Y-%m-%dT%H:%M:%SZ)"
  echo "Scope: public web + paste sites + GitHub mirrors"
  echo ""
  echo "## Searches"
  echo "- site:pastebin.com OR site:ghostbin.com OR site:hastebin.com OR site:0x0.st \"intricos777\" OR \"living-sin\" OR \"polsia\" OR \"space-edge\""
  echo "- site:github.com \"intricos777-dot\" OR \"living-sin-search\" OR \"lin-antimalware-tools\" OR \"code-theft-evidence\""
  echo "- \"Blue Dot Enforcement\" OR \"BDE patrol\" OR \"standalone_health.py\" OR \"lin-antimalware bridge\""
  echo "- \"local-emergency-patrol\" OR \"polsia-cli\" OR \"quantum-loop\" OR \"profit-widget\""
  echo ""
  echo "## Tor/Onion (requires tor service)"
  if command -v torify >/dev/null 2>&1 && command -v curl >/dev/null 2>&1; then
    echo "- torify check: tor is available for onion scans"
  else
    echo "- tor is NOT available; install tor + torify for onion checks"
  fi
  echo ""
  echo "## Action"
  echo "1. If match found, capture URL + content excerpt"
  echo "2. Update hashes/ip-manifest.json with infringement timestamp"
  echo "3. Prepare DMCA takedown using docs/dmca-template-github.md"
  echo "4. Escalate to legal counsel if pattern persists"
} > "$REPORT"
echo "$REPORT"
