# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
"""Smoke tests for japanese-imports-llc."""
import unittest
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.inventory import add_item, list_items
from integrations.supplier_registry import add_supplier, list_suppliers

class InventoryTests(unittest.TestCase):
    def test_add_item(self):
        item = add_item({
            "sku": "JP-TEST-001",
            "category": "modern",
            "title": "Test item",
            "origin": "Japan",
            "year_range": "2024",
            "condition": "new",
            "weight_kg": 0.1,
            "declared_value_usd": 10,
            "provenance": "Test",
            "status": "listed"
        })
        self.assertIn("id", item)

    def test_list_items(self):
        items = list_items()
        self.assertTrue(len(items) >= 1)

class SupplierTests(unittest.TestCase):
    def test_add_supplier(self):
        supplier = add_supplier({
            "name": "Test Supplier",
            "category": "drone_robotics",
            "country": "Japan",
            "contact": "test@example.local",
            "verified": False,
            "notes": "Test"
        })
        self.assertIn("id", supplier)

    def test_list_suppliers(self):
        suppliers = list_suppliers()
        self.assertTrue(len(suppliers) >= 1)

if __name__ == '__main__':
    unittest.main()
