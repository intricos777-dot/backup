# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
"""Tests for beverage catalog."""
import unittest
from pathlib import Path

REPO = Path("/home/livings/Projects/beverage-company")


class TestBeverageCatalog(unittest.TestCase):
    def test_catalog_loads(self):
        from src.beverage_catalog import load_catalog, list_products
        catalog = load_catalog()
        self.assertIn("products", catalog)
        self.assertTrue(len(list_products()) > 0)

    def test_product_by_id(self):
        from src.beverage_catalog import product_by_id
        p = product_by_id("zen-fizz")
        self.assertIsNotNone(p)
        self.assertEqual(p["name"], "Zen Fizz")
        self.assertIn("matcha", p["ingredients"])

    def test_products_by_category(self):
        from src.beverage_catalog import products_by_category
        sodas = products_by_category("sparkling_soda")
        self.assertTrue(len(sodas) > 0)
        for s in sodas:
            self.assertEqual(s["category"], "sparkling_soda")

    def test_regional_flavors(self):
        from src.beverage_catalog import regional_flavors
        asia = regional_flavors("Japan")
        self.assertTrue(len(asia) > 0)
        self.assertEqual(asia[0]["region"], "Japan")

    def test_game_collaboration_drinks_exist(self):
        from src.beverage_catalog import list_products
        game_drinks = [p for p in list_products() if p.get("game_studio")]
        self.assertTrue(len(game_drinks) > 0, "Expected game collaboration drinks")
        names = [p["name"] for p in game_drinks]
        self.assertIn("Sunset Sasparilla", names)
        self.assertIn("Estus Flask", names)
        self.assertIn("Doom Rip & Tear", names)

    def test_sunset_sasparilla_fields(self):
        from src.beverage_catalog import product_by_id
        result = product_by_id("sunset-sasparilla")
        self.assertIsNotNone(result, "sunset-sasparilla missing")
        p = result
        self.assertIsInstance(p, dict)
        self.assertEqual(p["category"], "sparkling_soda")
        self.assertEqual(p["game_studio"], "Obsidian Entertainment")
        self.assertIn("Fallout", p.get("inspired_by", ""))

    def test_limited_game_collabs(self):
        from src.beverage_catalog import list_products, products_by_category
        limited = [p for p in list_products() if p.get("limited")]
        self.assertTrue(len(limited) > 0)
        limited_names = [p["name"] for p in limited]
        for expected in ["Estus Flask", "Halo Blast", "Doom Rip & Tear"]:
            self.assertIn(expected, limited_names)

    def test_studio_presence(self):
        from src.beverage_catalog import list_products
        studios = {p.get("game_studio") for p in list_products() if p.get("game_studio")}
        self.assertTrue(len(studios) >= 5)
        for expected in ["Obsidian Entertainment", "FromSoftware", "Valve"]:
            self.assertIn(expected, studios)

    def test_self_heal_script_executable(self):
        import os
        path = REPO / "scripts/self-heal.sh"
        self.assertTrue(path.exists())
        self.assertTrue(os.access(path, os.X_OK))


if __name__ == "__main__":
    unittest.main()
