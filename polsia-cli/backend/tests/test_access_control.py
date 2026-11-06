# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import unittest
from app.services.access_control import PolsiaAccessPolicy

class TestAccessControl(unittest.TestCase):
    def test_owner_allowed(self):
        pol = PolsiaAccessPolicy(allowed_principals=["owner"])
        self.assertTrue(pol.allowed("owner", "write", "payroll"))

    def test_other_denied(self):
        pol = PolsiaAccessPolicy(allowed_principals=["owner"])
        self.assertFalse(pol.allowed("dev", "write", "payroll"))

if __name__ == "__main__":
    unittest.main()
