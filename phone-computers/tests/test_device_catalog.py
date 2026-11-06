# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
"""Tests for phone-computers device catalog."""
import unittest
from pathlib import Path

REPO = Path("/home/livings/Projects/phone-computers")


class TestDeviceCatalog(unittest.TestCase):
    def test_specs_load(self):
        from src.device_catalog import load_specs, list_models
        specs = load_specs()
        self.assertIn("models", specs)
        self.assertEqual(len(list_models()), 3)

    def test_model_by_id(self):
        from src.device_catalog import model_by_id
        m = model_by_id("b2")
        self.assertIsNotNone(m)
        self.assertTrue(m["fpga"])
        self.assertEqual(m["memory_gb"], 32)

    def test_flagship_model(self):
        from src.device_catalog import flagship_model
        m = flagship_model()
        self.assertIsNotNone(m)
        self.assertEqual(m["id"], "c3")

    def test_readme_exists(self):
        self.assertTrue((REPO / "README.md").exists())


if __name__ == "__main__":
    unittest.main()
