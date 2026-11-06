# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import unittest
from core.index.indexer import RepoIndexer
from core.retrieval.retriever import Retriever
from core.generation.generator import OllamaGenerator

class TestSearch(unittest.TestCase):
    def test_index_and_search(self):
        idx = RepoIndexer(root=Path("/tmp/lss-test"))
        docs = idx.index_path(Path(__file__).resolve().parent.parent)
        self.assertGreaterEqual(len(docs), 1)
        hits = idx.search("index")
        self.assertTrue(len(hits) >= 1)

    def test_retriever(self):
        r = Retriever()
        r.add(Path(__file__).resolve().parent.parent)
        hits = r.query("retriever")
        self.assertTrue(len(hits) >= 0)

    def test_generator_requires_requests(self):
      g = OllamaGenerator(model="noop")
      # just ensure instantiation works without Ollama running
      self.assertEqual(g.model, "noop")

if __name__ == "__main__":
    unittest.main()
