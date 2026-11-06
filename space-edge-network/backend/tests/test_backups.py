# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import unittest
from satellite.backup.encrypted_store import EncryptedBackupStore

class TestBackups(unittest.TestCase):
    def test_store_and_load(self):
        store = EncryptedBackupStore(root=Path("/tmp/sen-backup-test"))
        chunk = store.store("c1", "sat-1", b"hello satellite")
        self.assertEqual(chunk.size_bytes, 15)
        loaded = store.load("c1", "sat-1")
        self.assertEqual(loaded, b"hello satellite")

if __name__ == "__main__":
    unittest.main()
