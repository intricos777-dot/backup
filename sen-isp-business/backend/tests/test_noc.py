# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import unittest
from backend.app.services.reconciliation import ReconciliationLedger

class TestNoc(unittest.TestCase):
    def test_reconciliation(self):
        ledger = ReconciliationLedger()
        rec = ledger.add("p1", "stripe", "primary-business", 10.0)
        rec.status = "paid"
        result = ledger.reconcile(10.0)
        self.assertEqual(result["delta"], 0.0)

if __name__ == "__main__":
    unittest.main()
