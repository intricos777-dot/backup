# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
"""Bitcoin Core RPC client stub + optional live connection."""
from __future__ import annotations

import os
import requests
from typing import Any


RPC_URL = os.getenv("BITCOIN_RPC_URL", "http://127.0.0.1:8332")
RPC_USER = os.getenv("BITCOIN_RPC_USER", "")
RPC_PASS = os.getenv("BITCOIN_RPC_PASS", "")


def _call(method: str, params: list[Any] | None = None) -> Any:
    payload = {
        "jsonrpc": "1.0",
        "id": "zeigiest-sim",
        "method": method,
        "params": params or [],
    }
    auth = (RPC_USER, RPC_PASS) if RPC_USER else None
    try:
        resp = requests.post(RPC_URL, json=payload, auth=auth, timeout=5)
        resp.raise_for_status()
        data = resp.json()
        if data.get("error"):
            raise RuntimeError(data["error"])
        return data.get("result")
    except Exception as exc:
        return {"_error": str(exc), "_mock": True}


def get_blockchain_info() -> dict[str, Any]:
    return _call("getblockchaininfo")


def get_network_hash_ps() -> dict[str, Any]:
    return _call("getnetworkhashps")


def get_difficulty() -> dict[str, Any]:
    return _call("getdifficulty")


def get_block_count() -> dict[str, Any]:
    return _call("getblockcount")
