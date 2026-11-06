# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import unittest
from backend.app.services.reconciliation import ReconciliationLedger
from backend.app.services.reporting import ReconciliationReporter

class TestReconciliationReports(unittest.TestCase):
    def test_generate_report(self):
        ledger = ReconciliationLedger()
        rec = ledger.add("p1", "stripe", "primary-business", 10.0)
        rec.status = "paid"
        reporter = ReconciliationReporter(output_dir=Path("/tmp/sen-reconciliation-test"))
        report = reporter.generate_report(ledger, 10.0)
        self.assertEqual(report["status"], "balanced")

if __name__ == "__main__":
    unittest.main()
