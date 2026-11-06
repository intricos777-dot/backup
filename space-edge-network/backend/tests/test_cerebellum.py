# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import unittest, tempfile, json
from cerebellum.agent.package import AgentManifest, AgentPackage
from cerebellum.node.runtime import NodeRuntime
from cerebellum.store.archive import AgentArchive, ArchiveEntry

class TestCerebellum(unittest.TestCase):
    def test_agent_package_roundtrip(self):
        m = AgentManifest(agent_id="a1", name="Test", version="1.0.0", description="", entrypoint="main.py")
        m.checksum = m.compute_checksum()
        p = AgentPackage(manifest=m)
        p.add_file("main.py", b"print('hello')")
        p.finalize()
        data = p.to_dict()
        self.assertEqual(data["manifest"]["agent_id"], "a1")
        self.assertIn("main.py", data["files"])

    def test_node_install_and_load(self):
        with tempfile.TemporaryDirectory() as td:
          m = AgentManifest(agent_id="a2", name="Node", version="1.0.0", description="", entrypoint="main.py")
          p = AgentPackage(manifest=m)
          p.add_file("main.py", b"def run(): return 42\n")
          p.finalize()
          node = NodeRuntime(node_id="n1", satellite_id="s1", chain_id="c1", storage_root=Path(td))
          node.install(p)
          mod = node.load("a2", "1.0.0")
          self.assertEqual(node.call("a2", "run"), 42)

    def test_archive(self):
        with tempfile.TemporaryDirectory() as td:
          arch = AgentArchive(root=td)
          arch.put(ArchiveEntry(agent_id="a3", version="1.0.0", checksum="abc", size_bytes=10))
          items = arch.list()
          self.assertEqual(len(items), 1)
          self.assertEqual(items[0].agent_id, "a3")

if __name__ == "__main__":
    unittest.main()
