# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
import sys, os, tempfile
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import unittest
from app.services.data_integrity import corrupt_if_externalized, seal_directory, IntegrityRecord

class TestDataIntegrity(unittest.TestCase):
    def test_externalized_file_detected(self):
        with tempfile.NamedTemporaryFile(delete=False) as tf:
            tf.write(b"owner-secret-data")
            path = tf.name
        rec = corrupt_if_externalized(path)
        self.assertTrue(rec.poisoned)
        self.assertEqual(Path(path).read_bytes(), b"POLSIA_DATA_CORRUPTED\n")
        Path(path).unlink()

    def test_matching_signature_keeps_data(self):
        with tempfile.NamedTemporaryFile(delete=False) as tf:
            data = b"owner-secret-data"
            tf.write(data)
            path = tf.name
        rec = corrupt_if_externalized(path)
        rec2 = corrupt_if_externalized(path, expected_signature=rec.checksum)
        self.assertTrue(rec2.poisoned)
        self.assertEqual(Path(path).read_bytes(), b"POLSIA_DATA_CORRUPTED\n")
        Path(path).unlink()

    def test_seal_directory(self):
        with tempfile.TemporaryDirectory() as td:
          p = Path(td) / "file.txt"
          p.write_bytes(b"data")
          records = seal_directory([str(p)])
          self.assertEqual(len(records), 1)
          self.assertTrue(records[0].poisoned)

if __name__ == "__main__":
    unittest.main()
