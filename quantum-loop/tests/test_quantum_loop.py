# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import unittest
from core.transport.node import NodeIdentity
from core.transport.channel import Channel
from core.resource.pool import ResourcePool
from core.scheduler.dispatcher import Dispatcher, Task
from core.security.attestation import Attestation

class TestQuantumLoop(unittest.TestCase):
    def test_node_identity(self):
        nid = NodeIdentity.generate_id("host1")
        self.assertEqual(len(nid), 16)

    def test_channel_roundtrip(self):
        ch = Channel(node_a="a", node_b="b", key=b"0"*32)
        plaintext = b"loop payload"
        ciphertext = ch.encrypt(plaintext)
        self.assertNotEqual(ciphertext, plaintext)
        self.assertEqual(ch.decrypt(ciphertext), plaintext)

    def test_resource_pool(self):
        pool = ResourcePool.from_local()
        self.assertGreaterEqual(pool.cpu.cores, 1)
        self.assertEqual(pool.cpu.available, pool.cpu.cores)

    def test_dispatcher(self):
        d = Dispatcher(nodes=["n1"])
        d.submit(Task(name="t1", payload=b"data"))
        task = d.next("n1")
        self.assertIsNotNone(task)
        self.assertEqual(task.name, "t1")

    def test_attestation(self):
        att = Attestation(node_id="n1", secret=b"secret")
        sig = att.sign(b"msg")
        self.assertTrue(att.verify(b"msg", sig))
        self.assertFalse(att.verify(b"other", sig))

if __name__ == "__main__":
    unittest.main()
