# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import unittest
from backend.app.services.provisioning import ProvisioningService

class TestProvisioning(unittest.TestCase):
    def test_create_and_provision(self):
        svc = ProvisioningService()
        acct = svc.create_account("cust-1", "user@example.com", "residential")
        self.assertEqual(acct.status, "pending")
        out = svc.provision("cust-1")
        self.assertEqual(out.status, "provisioned")
        self.assertIsNotNone(out.provisioned_at)

if __name__ == "__main__":
    unittest.main()
