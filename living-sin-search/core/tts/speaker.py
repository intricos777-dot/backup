# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
"""Local TTS wrapper using piper-tts."""
from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path
from typing import Literal

try:
  from piper.voice import PiperVoice  # type: ignore[import-untyped]
except Exception:  # pragma: no cover - optional dep
  PiperVoice = None  # type: ignore[misc,assignment]

@dataclass
class TtsResult:
  text: str
  voice: str
  output_path: str | None = None

class TtsSpeaker:
  def __init__(self, voice: str | None = None, output_dir: str | None = None) -> None:
    self.voice = voice or os.environ.get("LSS_TTS_VOICE", "en_US-lessac-medium")
    self.output_dir = Path(output_dir or os.environ.get("LSS_TTS_DIR", "/tmp/lss-tts"))
    self.output_dir.mkdir(parents=True, exist_ok=True)
    self._voice = None

  def _load(self) -> None:
    if PiperVoice is None:
      raise RuntimeError("piper-tts not installed")
    if self._voice is None:
      voice_path = os.environ.get("LSS_TTS_VOICE_PATH")
      if not voice_path:
        raise RuntimeError("LSS_TTS_VOICE_PATH must point to a .onnx piper voice model")
      self._voice = PiperVoice.load(voice_path)

  def speak(self, text: str) -> TtsResult:
    self._load()
    out = self.output_dir / f"tts-{hash(text)}.wav"
    self._voice.synthesize(text, str(out))
    return TtsResult(text=text, voice=self.voice, output_path=str(out))
