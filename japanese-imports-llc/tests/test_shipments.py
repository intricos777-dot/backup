# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
"""Smoke tests for japanese-imports-llc shipment manifest."""
import unittest
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.shipments import create_shipment, list_shipments

class ShipmentTests(unittest.TestCase):
    def test_create_shipment(self):
        before = len(list_shipments())
        shipment = create_shipment('Test Supplier', [{'sku':'TEST-1','qty':1}])
        self.assertIn('id', shipment)
        self.assertEqual(len(list_shipments()), before + 1)

if __name__ == '__main__':
    unittest.main()
