# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import unittest, base64
from security.bde.bios import BdeBiometrics
from security.crypto.keywrap import wrap_secret, unwrap_secret
from security.policy.chain_hardening import validate_chain_links, quarantine_rule
from security.access.policy import AccessPolicy
from app.routers.satellites import Satellite

class TestSecurityGrid(unittest.TestCase):
    def test_bde_biometric_enrollment(self):
        bde = BdeBiometrics()
        tpl = bde.enroll("op-1", "fingerprint", b"sample-bytes")
        self.assertEqual(tpl.factor, "fingerprint")
        self.assertTrue(bde.verify(tpl, b"sample-bytes"))
        self.assertFalse(bde.verify(tpl, b"wrong-bytes"))

    def test_key_wrap_roundtrip(self):
        key = b"0" * 32
        blob = wrap_secret("secret-data", key=key)
        self.assertIsInstance(blob, str)
        self.assertEqual(unwrap_secret(blob, key=key), "secret-data")

    def test_chain_hardening(self):
        sats = [
            Satellite(id="s1", name="a", status="active", orbit_type="LEO", inclination_deg=51.6, altitude_km=400.0, chain_id="c1"),
            Satellite(id="s2", name="b", status="active", orbit_type="LEO", inclination_deg=51.6, altitude_km=410.0, chain_id="c1"),
        ]
        issues = validate_chain_links(sats, "c1")
        self.assertEqual(issues, [])

    def test_access_policy(self):
        pol = AccessPolicy()
        self.assertTrue(pol.allowed("admin", "satellite.write"))
        self.assertTrue(pol.allowed("operator", "satellite.read"))
        self.assertFalse(pol.allowed("viewer", "satellite.write"))

    def test_quarantine_rule(self):
        self.assertTrue(quarantine_rule("critical", 3))
        self.assertFalse(quarantine_rule("low", 100))

if __name__ == "__main__":
    unittest.main()
