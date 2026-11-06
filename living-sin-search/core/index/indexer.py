# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
"""Local indexer for repos/docs/notes."""
from __future__ import annotations

import hashlib
import os
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Sequence

@dataclass
class Document:
  doc_id: str
  path: str
  title: str
  content: str
  source: str = "local"
  mime: str = "text/plain"
  created_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))
  updated_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))
  checksum: str = ""

@dataclass
class Index:
  documents: dict[str, Document] = field(default_factory=dict)

class RepoIndexer:
  def __init__(self, root: str | Path | None = None) -> None:
    self.root = Path(root or Path(os.environ.get("LSS_INDEX_ROOT", "/tmp/lss-index"))).expanduser().resolve()
    self.root.mkdir(parents=True, exist_ok=True)
    self.index = Index()

  def _checksum(self, content: str) -> str:
    return hashlib.sha256(content.encode("utf-8")).hexdigest()

  def _should_index(self, path: Path) -> bool:
    skip = {".git", "node_modules", "__pycache__", ".venv", "venv", "dist", "build"}
    return not any(part in skip for part in path.parts)

  def index_path(self, path: str | Path) -> list[Document]:
    root = Path(path)
    docs: list[Document] = []
    if root.is_file() and self._should_index(root):
      try:
        content = root.read_text(encoding="utf-8", errors="ignore")
      except Exception:
        return docs
      doc_id = self._checksum(content)
      docs.append(Document(doc_id=doc_id, path=str(root), title=root.name, content=content[:4000], checksum=doc_id))
    elif root.is_dir():
      for child in sorted(root.rglob("*")):
        if not self._should_index(child):
          continue
        if child.is_file():
          try:
            content = child.read_text(encoding="utf-8", errors="ignore")
          except Exception:
            continue
          if not content.strip():
            continue
          doc_id = self._checksum(content)
          docs.append(Document(doc_id=doc_id, path=str(child), title=child.name, content=content[:4000], checksum=doc_id))
    for doc in docs:
      self.index.documents[doc.doc_id] = doc
    return docs

  def search(self, query: str, limit: int = 10) -> list[Document]:
    q = query.lower().split()
    scored: list[tuple[int, Document]] = []
    for doc in self.index.documents.values():
      text = (doc.title + " " + doc.content).lower()
      score = sum(text.count(term) for term in q)
      if score:
        scored.append((score, doc))
    scored.sort(key=lambda x: x[0], reverse=True)
    return [d for _, d in scored[:limit]]
