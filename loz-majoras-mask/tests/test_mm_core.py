# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
"""Smoke tests for LOZ Majora's Mask build."""
from pathlib import Path

ROOT = Path('/home/livings/Projects/loz-majoras-mask')
BIN = ROOT / 'build' / 'mm'

def test_mm_binary_exists():
    assert BIN.exists(), 'mm binary missing'

if __name__ == '__main__':
    test_mm_binary_exists()
    print('[OK] mm smoke test passed')
