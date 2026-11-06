#!/usr/bin/env python3
# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
"""Living Sin Search CLI — on-demand query with bounded indexing."""
from __future__ import annotations

import argparse
import json
import os
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from core.index.indexer import RepoIndexer, Document
from core.retrieval.retriever import Retriever
from core.generation.generator import OllamaGenerator


# ---------------------------------------------------------------------------
# Bounded indexer — never OOMs on 60K+ file trees
# ---------------------------------------------------------------------------

MAX_FILE_SIZE = 500_000       # skip files larger than 500KB
MAX_INDEX_DOCS = 20_000       # cap total indexed documents
SKIP_EXTENSIONS = {
    ".pyc", ".pyo", ".so", ".o", ".a", ".dylib",
    ".png", ".jpg", ".jpeg", ".gif", ".bmp", ".ico", ".webp",
    ".mp3", ".mp4", ".avi", ".mkv", ".flac", ".wav",
    ".zip", ".tar", ".gz", ".bz2", ".xz", ".7z",
    ".exe", ".dll", ".bin", ".dat", ".db", ".sqlite",
    ".woff", ".woff2", ".ttf", ".eot",
}

SKIP_DIRS = {
    ".git", "node_modules", "__pycache__", ".venv", "venv",
    "dist", "build", "CMakeFiles", "cmake-build-debug",
    ".cargo", ".gem", ".cache", ".local", ".npm",
    "target", "bower_components", ".tox", ".eggs",
    "build_minios", ".gradle", ".idea", ".vscode",
}


def is_indexable(path: Path) -> bool:
    """Quick check: skip binaries, huge files, and build artefacts."""
    if path.suffix.lower() in SKIP_EXTENSIONS:
        return False
    try:
        if path.stat().st_size > MAX_FILE_SIZE:
            return False
    except OSError:
        return False
    parts = path.parts
    for skip in SKIP_DIRS:
        if skip in parts:
            return False
    return True


class BoundedIndexer(RepoIndexer):
    """RepoIndexer with hard caps to prevent OOM on large trees."""

    def __init__(self, root: str | Path | None = None) -> None:
        super().__init__(root=root)
        self._indexed_count = 0
        self._skipped_count = 0

    def index_path(self, path: str | Path) -> list[Document]:
        root = Path(path)
        docs: list[Document] = []

        if root.is_file():
            if not is_indexable(root):
                self._skipped_count += 1
                return docs
            return super().index_path(path)

        # Directory walk — bounded
        for child in sorted(root.rglob("*")):
            if self._indexed_count >= MAX_INDEX_DOCS:
                self._skipped_count += 1
                continue
            if not is_indexable(child):
                self._skipped_count += 1
                continue
            if not child.is_file():
                continue
            try:
                content = child.read_text(encoding="utf-8", errors="ignore")
            except Exception:
                self._skipped_count += 1
                continue
            if not content.strip():
                self._skipped_count += 1
                continue
            # Truncate content for indexing (keep first 2000 chars)
            doc_id = self._checksum(content)
            doc = Document(
                doc_id=doc_id,
                path=str(child),
                title=child.name,
                content=content[:2000],
                checksum=doc_id,
            )
            self.index.documents[doc_id] = doc
            docs.append(doc)
            self._indexed_count += 1

        return docs

    def stats(self) -> dict:
        return {
            "indexed": self._indexed_count,
            "skipped": self._skipped_count,
            "total_docs": len(self.index.documents),
        }


# ---------------------------------------------------------------------------
# Modes
# ---------------------------------------------------------------------------

def build_index(index_root: str, scan_paths: list[str]) -> dict:
    """Build (or refresh) the index and return stats."""
    indexer = BoundedIndexer(root=index_root)
    total = 0
    for p in scan_paths:
        t0 = time.time()
        docs = indexer.index_path(p)
        elapsed = time.time() - t0
        total += len(docs)
        print(f"[lss] indexed {len(docs)} docs from {p} ({elapsed:.1f}s)", flush=True)
    stats = indexer.stats()
    stats["total_time"] = sum(
        (time.time() - t0) for t0 in [0]  # placeholder
    )
    print(f"[lss] index built: {stats}", flush=True)
    return stats


def load_index(index_root: str) -> BoundedIndexer | None:
    """Try to load an existing index from disk.

    The base RepoIndexer stores nothing persistent — this checks whether
    the index root directory exists and has content, then creates a fresh
    in-memory index. For a real persistent index we'd serialize to disk,
    but for this scaffold we re-index on each trigger with bounds.
    """
    root = Path(index_root)
    if root.exists() and any(root.iterdir()):
        # Has previous index data — but our indexer is in-memory only.
        # We still re-index but bounded.
        return None
    return None


def answer_query(query: str, index_root: str, scan_paths: list[str],
                 limit: int = 5) -> str:
    """Build bounded index, then answer the query."""
    print(f"[lss] answering: '{query}'", flush=True)
    print(f"[lss] scan: {scan_paths}", flush=True)

    # Build bounded index
    indexer = BoundedIndexer(root=index_root)
    for p in scan_paths:
        indexer.index_path(p)

    stats = indexer.stats()
    print(f"[lss] index: {stats['total_docs']} docs ({stats['skipped']} skipped)", flush=True)

    if stats["total_docs"] == 0:
        return "No documents indexed — nothing to search."

    retriever = Retriever(indexer=indexer)
    docs = retriever.query(query, limit=limit)

    if not docs:
        return f"No results for '{query}'."

    context = [d.content for d in docs]
    generator = OllamaGenerator()
    result = generator.generate(query, context=context)
    return result.answer


def main(argv: list[str] | None = None) -> int:
    argv = argv or sys.argv[1:]
    parser = argparse.ArgumentParser(prog="lss", description="Living Sin Search")
    parser.add_argument("--index-root", default=os.environ.get(
        "LSS_INDEX_ROOT", str(Path.home() / ".local" / "share" / "lss-index")),
        help="Index storage root")
    parser.add_argument("--scan", nargs="*", default=None,
                        help="Paths to scan (default: ~/Projects)")
    parser.add_argument("--query", default=None,
                        help="Query to answer (for service mode)")
    parser.add_argument("query_pos", nargs="?", default=None,
                        help="Query positional (legacy)")
    parser.add_argument("paths", nargs="*", default=None,
                        help="Paths (legacy)")
    args = parser.parse_args(argv)

    scan_paths = args.scan or [str(Path.home() / "Projects")]

    # Determine query: --query flag or positional
    query = args.query or args.query_pos
    paths = args.paths or scan_paths

    if not query:
        print("Usage: lss --query 'your query' [--scan path1 path2]")
        print("       lss --index-root /path --scan path1 path2 --query 'query'")
        return 0

    answer = answer_query(query, args.index_root, scan_paths, limit=5)
    print(answer, flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
