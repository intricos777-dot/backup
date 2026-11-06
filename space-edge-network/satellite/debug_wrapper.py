# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
"""Self-debugging wrapper for satellite operations."""
from __future__ import annotations
import functools
import logging
import threading
import traceback
from datetime import datetime, timezone
from typing import Callable, Awaitable

logger = logging.getLogger("space-edge.satellite.debug")

class SatelliteDebugWrapper:
  def __init__(self, satellite_id: str) -> None:
    self.satellite_id = satellite_id
    self.trace: list[dict] = []
    self._lock = threading.Lock()

  def log(self, event: str, **meta) -> None:
    with self._lock:
      self.trace.append({
        "ts": datetime.now(timezone.utc).isoformat(),
        "satellite_id": self.satellite_id,
        "event": event,
        **meta,
      })
      logger.debug("SAT %s %s %s", self.satellite_id, event, meta)

  def trace_method(self, func: Callable[..., Awaitable] | Callable) -> Callable:
    @functools.wraps(func)
    def wrapper(*args, **kwargs):
      self.log("call", func=func.__name__)
      try:
        out = func(*args, **kwargs)
        self.log("success", func=func.__name__)
        return out
      except Exception as exc:
        self.log("error", func=func.__name__, error=str(exc), tb=traceback.format_exc(limit=2))
        raise
    return wrapper

  def recent(self, limit: int = 20) -> list[dict]:
    with self._lock:
      return self.trace[-limit:]
