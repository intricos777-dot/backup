# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import unittest
from ground.isp.edge.client import EarthnetEdgeClient, EdgeConnection

class TestEdgeClient(unittest.TestCase):
    def test_connect(self):
        client = EarthnetEdgeClient()
        status = client.connect()
        self.assertEqual(status.status, "connected")
        self.assertEqual(status.uplink, "earthnet")

    def test_disconnect(self):
        client = EarthnetEdgeClient()
        client.connect()
        status = client.disconnect()
        self.assertEqual(status.status, "disconnected")

if __name__ == "__main__":
    unittest.main()
