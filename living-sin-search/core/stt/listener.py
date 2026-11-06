# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
"""Local STT wrapper using faster-whisper."""
from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path
from typing import Literal

try:
  from faster_whisper import WhisperModel  # type: ignore[import-untyped]
except Exception:  # pragma: no cover - optional dep
  WhisperModel = None  # type: ignore[misc,assignment]

@dataclass
class SttResult:
  text: str
  language: str
  duration_ms: int = 0

class SttListener:
  def __init__(self, model: str | None = None, device: str = "cpu") -> None:
    self.model_name = model or os.environ.get("LSS_STT_MODEL", "tiny")
    self.device = device or os.environ.get("LSS_STT_DEVICE", "cpu")
    self._model = None

  def _load(self) -> None:
    if WhisperModel is None:
      raise RuntimeError("faster-whisper not installed")
    if self._model is None:
      self._model = WhisperModel(self.model_name, device=self.device, compute_type="int8")

  def transcribe(self, audio_path: str, language: str = "en") -> SttResult:
    self._load()
    segments, info = self._model.transcribe(audio_path, beam_size=1, language=language)
    text = "".join(segment.text for segment in segments)
    return SttResult(text=text.strip(), language=language, duration_ms=int(info.duration * 1000))
