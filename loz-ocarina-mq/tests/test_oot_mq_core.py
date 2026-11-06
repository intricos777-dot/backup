# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
"""Smoke tests for LOZ OoT Master Quest build."""
from pathlib import Path

ROOT = Path('/home/livings/Projects/loz-ocarina-mq')
BIN = ROOT / 'build' / 'oot-mq'

def test_oot_mq_binary_exists():
    assert BIN.exists(), 'oot-mq binary missing'

if __name__ == '__main__':
    test_oot_mq_binary_exists()
    print('[OK] oot-mq smoke test passed')
