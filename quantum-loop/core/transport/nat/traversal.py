# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
"""NAT traversal helpers for node attach."""
from __future__ import annotations

import socket
from dataclasses import dataclass
from typing import Sequence

@dataclass
class NatInfo:
  local_port: int
  public_ip: str | None = None
  public_port: int | None = None

def detect_local_ip() -> str | None:
  try:
    with socket.create_connection(("1.1.1.1", 80), timeout=2) as s:
      return s.getsockname()[0]
  except Exception:
    return None

def probe_udp_hole(sock: socket.socket, peer: tuple[str, int]) -> bool:
  try:
    sock.sendto(b"QL-PING", peer)
    return True
  except Exception:
    return False
