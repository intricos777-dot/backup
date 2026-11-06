# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import unittest
from app.services.payroll import estimate_shift_pay, estimate_incident_bonus

class TestPayroll(unittest.TestCase):
    def test_shift_pay(self):
        self.assertEqual(estimate_shift_pay(2.5, 30.0), 75.0)

    def test_incident_bonus(self):
        self.assertEqual(estimate_incident_bonus(3, True), 100.0)
        self.assertEqual(estimate_incident_bonus(3, False), 0.0)

if __name__ == "__main__":
    unittest.main()
