#!/usr/bin/env bash
# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
set -euo pipefail
export PYTHONPATH=/home/livings/Projects/lin-antimalware-tools
decision=$(python3 -c "from tools.bridge import request; print(request('supercode','integrity.read').get('allowed', 'false'))" 2>/dev/null || echo 'false')
if [ "$decision" != 'true' ]; then
  echo 'POLICY BLOCK: supercode not authorized by lin-antimalware bridge' >&2
  exit 1
fi
exec /usr/bin/supercode "$@"
