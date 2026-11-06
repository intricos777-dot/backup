# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import unittest
from app.services.fund_routing import get_allowed_accounts, validate_payout
from app.services.access_control import PolsiaAccessPolicy
from app.services.data_integrity import seal_directory

class TestSecurityHardening(unittest.TestCase):
    def test_only_two_allowed_accounts(self):
        accounts = get_allowed_accounts()
        self.assertEqual(len(accounts), 2)
        emails = {a.email for a in accounts}
        self.assertEqual(emails, {"intricos777@gmail.com"})

    def test_payroll_blocked_for_non_owner(self):
        with self.assertRaises(PermissionError):
            validate_payout("stripe", "other-account", "other@example.com")

    def test_access_policy_denies_unknown(self):
        pol = PolsiaAccessPolicy(allowed_principals=["owner"])
        self.assertFalse(pol.allowed("random-dev", "read", "anything"))

if __name__ == "__main__":
    unittest.main()
