# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
"""Simple circuit breaker for drone action calls."""
from __future__ import annotations
import time
import threading
from datetime import datetime, timezone
from enum import Enum

class CBState(Enum):
  CLOSED = "closed"
  OPEN = "open"
  HALF_OPEN = "half_open"

class CircuitBreaker:
  def __init__(self, failure_threshold: int = 3, recovery_timeout_s: float = 10.0) -> None:
    self.failure_threshold = failure_threshold
    self.recovery_timeout_s = recovery_timeout_s
    self.state = CBState.CLOSED
    self.failures = 0
    self.last_failure: float = 0.0
    self._lock = threading.Lock()

  def allow(self) -> bool:
    with self._lock:
      if self.state == CBState.OPEN:
        if time.time() - self.last_failure >= self.recovery_timeout_s:
          self.state = CBState.HALF_OPEN
          return True
        return False
      return True

  def record_success(self) -> None:
    with self._lock:
      self.failures = 0
      self.state = CBState.CLOSED

  def record_failure(self) -> None:
    with self._lock:
      self.failures += 1
      self.last_failure = time.time()
      if self.failures >= self.failure_threshold:
        self.state = CBState.OPEN

  def wrap(self, func):
    @func.__wrapped__ if hasattr(func, "__wrapped__") else func
    def wrapper(*args, **kwargs):
      if not self.allow():
        raise RuntimeError("circuit_open")
      try:
        out = func(*args, **kwargs)
        self.record_success()
        return out
      except Exception:
        self.record_failure()
        raise
    return wrapper
