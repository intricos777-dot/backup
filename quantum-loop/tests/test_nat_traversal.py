# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import unittest
from core.transport.nat.traversal import detect_local_ip
from core.transport.mesh.router import MeshRouter
from core.resource.gpu.cuda import CudaPool
from core.scheduler.steal.stealing import WorkStealingScheduler
from core.scheduler.failover.ha import FailoverScheduler
from core.scheduler.dispatcher import Dispatcher, Task

class TestAdvancedQuantumLoop(unittest.TestCase):
    def test_local_ip_detected(self):
        ip = detect_local_ip()
        self.assertTrue(ip is None or "." in ip)

    def test_mesh_route(self):
        router = MeshRouter(["a", "b", "c"])
        route = router.best_route("a", "b")
        self.assertEqual(route.path, ["a", "b"])

    def test_cuda_pool_empty_by_default(self):
        pool = CudaPool.from_local()
        self.assertEqual(len(pool.devices), 0)

    def test_work_stealing(self):
        d = Dispatcher(nodes=["n1"])
        d.submit(Task(name="t1", payload=b"data"))
        s = WorkStealingScheduler(d)
        t = s.steal("n1", ["n1"])
        self.assertEqual(t.name, "t1")

    def test_failover_detection(self):
        d = Dispatcher(nodes=["n1"])
        ha = FailoverScheduler(d)
        ha.heartbeat("n1")
        failed = ha.detect_failures(timeout_seconds=0)
        self.assertIn("n1", failed)

if __name__ == "__main__":
    unittest.main()
