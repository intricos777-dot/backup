# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import unittest
from app.services.subsidies import eligible_programs

class TestSubsidies(unittest.TestCase):
    def test_rural_program(self):
        programs = eligible_programs("rural", 10)
        self.assertIn("rural-response-access", programs)

    def test_high_volume_program(self):
        programs = eligible_programs("suburban", 75)
        self.assertIn("high-volume-response", programs)

if __name__ == "__main__":
    unittest.main()
