# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import unittest, base64
from core.state.store import encrypt_state, decrypt_state
from core.tts.speaker import TtsSpeaker
from core.stt.listener import SttListener

class TestVoicePipeline(unittest.TestCase):
    def test_encrypted_state_roundtrip(self):
        key = base64.b64encode(b"01234567890123456789012345678901").decode("ascii")
        data = {"foo": "bar", "count": 5}
        blob = encrypt_state(data, key=base64.b64decode(key))
        self.assertIsInstance(blob, str)
        out = decrypt_state(blob, key=base64.b64decode(key))
        self.assertEqual(out, data)

    def test_tts_speaker_init(self):
        speaker = TtsSpeaker()
        self.assertIsNotNone(speaker.voice)

    def test_stt_listener_init(self):
        listener = SttListener()
        self.assertEqual(listener.model_name, "tiny")

    def test_web_search_offline(self):
        from core.web.search import WebSearch
        ws = WebSearch()
        self.assertEqual(ws.engine, "offline")
        self.assertEqual(ws.search("test"), [])

if __name__ == "__main__":
    unittest.main()
