#!/usr/bin/env bash
# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
set -euo pipefail
INFRINGEMENT_URL="${1:-}"
if [ -z "$INFRINGEMENT_URL" ]; then
  echo "Usage: $0 <infringing_url>"
  exit 1
fi
TIMESTAMP=$(date -u +%Y%m%d-%H%M%S)
EVIDENCE_DIR="/home/sin/Projects/code-theft-evidence/evidence"
mkdir -p "$EVIDENCE_DIR"
# Record infringement
cat > "$EVIDENCE_DIR/infringement-$TIMESTAMP.json" <<JSON
{
  "timestamp_utc": "$(date -u +%Y-%m-%dT%H:%M:%SZ)",
  "url": "$INFRINGEMENT_URL",
  "action": "pending_dmca",
  "manifest_attached": "ip-manifest.json",
  "notes": "Take legal counsel before sending takedown requests"
}
JSON
# Update manifest with infringement record
python3 - <<PY
import json, sys
from pathlib import Path
p = Path('/home/sin/Projects/code-theft-evidence/hashes/ip-manifest.json')
m = json.loads(p.read_text())
m.setdefault('infringements', []).append({
  'timestamp_utc': '$TIMESTAMP',
  'url': '$INFRINGEMENT_URL',
  'status': 'pending_dmca'
})
p.write_text(json.dumps(m, indent=2))
PY
echo "Infringement recorded: $EVIDENCE_DIR/infringement-$TIMESTAMP.json"
echo "Next: use docs/dmca-template-github.md and consult legal counsel"
