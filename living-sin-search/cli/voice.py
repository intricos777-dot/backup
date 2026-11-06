#!/usr/bin/env python3
# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
"""Voice mode: STT -> search -> TTS."""
from __future__ import annotations

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from core.stt.listener import SttListener
from core.index.indexer import RepoIndexer
from core.retrieval.retriever import Retriever
from core.generation.generator import OllamaGenerator
from core.tts.speaker import TtsSpeaker

def main(argv: list[str] | None = None) -> int:
  argv = argv or sys.argv[1:]
  if not argv:
    print("Usage: lss-voice <audio.wav> [paths...]")
    return 0
  audio = argv[0]
  paths = argv[1:] or [str(Path.home() / "Projects")]
  stt = SttListener()
  result = stt.transcribe(audio)
  print(f"Transcribed: {result.text}")
  retriever = Retriever()
  for path in paths:
    retriever.add(path)
  docs = retriever.query(result.text, limit=5)
  context = [d.content for d in docs]
  generator = OllamaGenerator()
  answer = generator.generate(result.text, context=context)
  print(answer.answer)
  speaker = TtsSpeaker()
  out = speaker.speak(answer.answer)
  print(f"Audio: {out.output_path}")
  return 0

if __name__ == "__main__":
  raise SystemExit(main())
