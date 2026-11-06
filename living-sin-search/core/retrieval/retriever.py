# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
"""Retrieval wrapper around local index."""
from __future__ import annotations

from core.index.indexer import RepoIndexer, Document

class Retriever:
  def __init__(self, indexer: RepoIndexer | None = None) -> None:
    self.indexer = indexer or RepoIndexer()

  def add(self, path: str) -> list[Document]:
    return self.indexer.index_path(path)

  def query(self, text: str, limit: int = 10) -> list[Document]:
    return self.indexer.search(text, limit=limit)
