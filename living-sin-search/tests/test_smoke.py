#!/usr/bin/env python3
# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
"""Living Sin Search — on-demand query smoke test."""
import os
import sys
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from cli.lss import BoundedIndexer, answer_query
from core.generation.generator import OllamaGenerator
from core.index.indexer import RepoIndexer
from core.retrieval.retriever import Retriever

TEST_INDEX = os.path.join(os.environ.get("TMPDIR", "/tmp"), "lss-smoke-index")
TEST_FILES = [
    "/home/livings/Projects/living-sin-search/README.md",
]


def test_bounded_indexer():
    """Verify the bounded indexer stays under caps and skips junk."""
    os.makedirs(TEST_INDEX, exist_ok=True)
    idx = BoundedIndexer(root=TEST_INDEX)
    t0 = time.time()
    for p in TEST_FILES:
        idx.index_path(p)
    elapsed = time.time() - t0
    stats = idx.stats()
    print(f"bounded_indexer: {stats['total_docs']} docs in {elapsed:.3f}s "
          f"(indexed={stats['indexed']}, skipped={stats['skipped']})")
    assert stats["total_docs"] <= 20_000, f"Index exceeds cap: {stats['total_docs']}"
    assert elapsed < 5, f"Indexing too slow: {elapsed:.3f}s"
    assert stats["total_docs"] >= 1, "No docs indexed"
    print("  PASS")
    return True


def test_ollama_generation():
    """Verify Ollama responds to a minimal prompt."""
    t0 = time.time()
    gen = OllamaGenerator(model="hermes-local:latest")
    result = gen.generate("What is 2+2? Answer in one sentence.", max_tokens=20)
    elapsed = time.time() - t0
    print(f"ollama_generation: {elapsed:.1f}s  answer={result.answer[:80]}")
    assert len(result.answer) > 0, "Empty Ollama response"
    assert elapsed < 60, f"Ollama too slow: {elapsed:.1f}s"
    print("  PASS")
    return True


def test_answer_query():
    """End-to-end: bounded index + retrieve + generate with small context."""
    os.makedirs(TEST_INDEX, exist_ok=True)
    q = "what is this project"
    answer = answer_query(q, TEST_INDEX, TEST_FILES, limit=5)
    print(f"answer_query: '{q}' -> {answer[:200]}")
    assert isinstance(answer, str) and len(answer) > 0, "Empty answer"
    print("  PASS")
    return True


if __name__ == "__main__":
    try:
        test_bounded_indexer()
        test_ollama_generation()
        test_answer_query()
        print("\nAll smoke tests passed.")
        sys.exit(0)
    except Exception as e:
        print(f"\nSmoke test FAILED: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
