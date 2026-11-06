# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
"""Local LLM generation via Ollama."""
from __future__ import annotations

import os
from dataclasses import dataclass
from typing import Sequence

try:
  import requests  # type: ignore[import-untyped]
except Exception:  # pragma: no cover - optional dep
  requests = None  # type: ignore[assignment]

@dataclass
class GenerationResult:
  answer: str
  model: str
  tokens_used: int = 0

class OllamaGenerator:
  def __init__(self, base_url: str | None = None, model: str | None = None) -> None:
    self.base_url = base_url or os.environ.get("OLLAMA_HOST", "http://127.0.0.1:11434")
    self.model = model or os.environ.get("LSS_MODEL", "hermes-local:latest")

  def generate(self, prompt: str, context: Sequence[str] | None = None, max_tokens: int = 512) -> GenerationResult:
    if requests is None:
      raise RuntimeError("requests package required for Ollama generation")
    context_text = "\n".join(context or [])[:12000]
    payload = {
      "model": self.model,
      "prompt": f"Context:\n{context_text}\n\nQuestion: {prompt}\nAnswer:",
      "stream": False,
      "options": {"num_predict": max_tokens},
    }
    r = requests.post(f"{self.base_url}/api/generate", json=payload, timeout=120)
    r.raise_for_status()
    data = r.json()
    return GenerationResult(answer=(data.get("response") or "").strip(), model=self.model, tokens_used=int(data.get("eval_count") or 0))
