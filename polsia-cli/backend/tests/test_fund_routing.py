# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import unittest
from app.services.fund_routing import validate_payout

class TestFundRouting(unittest.TestCase):
    def test_only_owner_paypal_allowed(self):
        self.assertEqual(validate_payout("paypal", "primary-business", "intricos777@gmail.com").email, "intricos777@gmail.com")

    def test_only_owner_stripe_allowed(self):
        self.assertEqual(validate_payout("stripe", "primary-business", "intricos777@gmail.com").email, "intricos777@gmail.com")

    def test_other_destination_blocked(self):
        with self.assertRaises(PermissionError):
            validate_payout("paypal", "other", "other@example.com")

if __name__ == "__main__":
    unittest.main()
