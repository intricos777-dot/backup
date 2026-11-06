# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
"""Tests for neuromorphic node sync to Cerebellum/Satalight grid."""
import unittest
from pathlib import Path

from app.services.neuromorphic_sync import (
    load_neuromorphic_nodes,
    map_node_to_cerebellum,
    sync_all,
    node_for_name,
)


class TestNeuromorphicSync(unittest.TestCase):
    def test_load_nodes_returns_list(self):
        nodes = load_neuromorphic_nodes()
        self.assertIsInstance(nodes, list)
        self.assertTrue(len(nodes) > 0)

    def test_map_node_fields(self):
        mapped = map_node_to_cerebellum({
            "name": "Lia",
            "vm": "vm-lam",
            "role": "chat",
            "actions": ["scan.read"],
        })
        self.assertEqual(mapped["node_id"], "Lia")
        self.assertEqual(mapped["satellite_id"], "vm-lam")
        self.assertEqual(mapped["chain_id"], "neuromorphic")
        self.assertIn("chat", mapped["loaded_agents"])
        self.assertIn("scan.read", mapped["actions"])

    def test_sync_all_maps_all_nodes(self):
        nodes = load_neuromorphic_nodes()
        mapped = sync_all()
        self.assertEqual(len(mapped), len(nodes))

    def test_node_for_name_found(self):
        node = node_for_name("Lia")
        self.assertIsNotNone(node)
        self.assertEqual(node["node_id"], "Lia")

    def test_node_for_name_missing(self):
        self.assertIsNone(node_for_name("nonexistent-node"))

    def test_router_list_endpoint(self):
        from fastapi.testclient import TestClient
        from app.main import app
        client = TestClient(app)
        r = client.get("/v1/neuromorphic")
        self.assertEqual(r.status_code, 200)
        body = r.json()
        self.assertIn("items", body)
        self.assertTrue(len(body["items"]) > 0)

    def test_router_get_endpoint(self):
        from fastapi.testclient import TestClient
        from app.main import app
        client = TestClient(app)
        r = client.get("/v1/neuromorphic/Lia")
        self.assertEqual(r.status_code, 200)
        body = r.json()
        self.assertIn("items", body)
        self.assertEqual(len(body["items"]), 1)
        self.assertEqual(body["items"][0]["node_id"], "Lia")


if __name__ == "__main__":
    unittest.main()
