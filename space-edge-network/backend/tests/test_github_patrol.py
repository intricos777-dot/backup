# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import unittest
from unittest.mock import MagicMock
from security.bde.patrols.scheduler import PatrolScheduler

class TestGithubPatrol(unittest.TestCase):
  def test_patrol_scheduler_offline(self):
    scheduler = PatrolScheduler(store_path=Path("/tmp/sen-patrol-test.json"))
    fake = MagicMock()
    fake.search.return_value = []
    fake.recommend.return_value = []
    scheduler.patrol = fake
    runs = scheduler.run(["python security tools"], min_stars=0)
    self.assertTrue(len(runs) >= 1)
    self.assertTrue(hasattr(runs[0], "recommended"))
    fake.search.assert_called_once()

if __name__ == "__main__":
    unittest.main()
