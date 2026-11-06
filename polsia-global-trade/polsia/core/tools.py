# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
import json
import os
import urllib.request
import urllib.parse
from typing import Any, Optional


class Tools:
    def __init__(self, config: dict):
        self.config = config

    def api_get_json(self, url: str, retries: int = 2) -> Optional[Any]:
        data = self.api_get(url, retries)
        if not data:
            return None
        try:
            return json.loads(data)
        except (json.JSONDecodeError, TypeError):
            return None

    def api_get(self, url: str, retries: int = 2) -> Optional[str]:
        for attempt in range(retries + 1):
            try:
                resp = urllib.request.urlopen(url, timeout=10)
                return resp.read().decode()
            except Exception as e:
                if attempt < retries:
                    continue
                return None

    def api_post(self, url: str, data: dict[str, Any], retries: int = 2) -> Optional[Any]:
        for attempt in range(retries + 1):
            try:
                encoded = urllib.parse.urlencode(data).encode()
                req = urllib.request.Request(url, data=encoded, method="POST")
                resp = urllib.request.urlopen(req, timeout=10)
                return json.loads(resp.read().decode())
            except Exception as e:
                if attempt < retries:
                    continue
                return None
