# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
"""CPU mining task model for satellite edge nodes.

Supported: scrypt-family coins via configurable wallet/worker labels.
"""
from __future__ import annotations

import hashlib
import os
import random
import threading
from dataclasses import dataclass, field
from typing import Callable

@dataclass
class WalletEntry:
  coin: str
  wallet: str
  worker: str = "sat-edge"
  pool_url: str | None = None

@dataclass
class MinerConfig:
  wallets: list[WalletEntry] = field(default_factory=list)
  threads: int = 1

  @property
  def primary(self) -> WalletEntry | None:
    return self.wallets[0] if self.wallets else None

@dataclass
class MiningStats:
  coin: str
  worker: str
  hashes: int = 0
  accepted: int = 0
  rejected: int = 0

class CpuMiningWorker:
  def __init__(self, config: MinerConfig, on_hash: Callable[[bytes], None] | None = None) -> None:
    self.config = config
    self.stats = MiningStats(coin=config.primary.coin if config.primary else "unknown", worker=config.primary.worker if config.primary else "unknown")
    self._stop = threading.Event()
    self._thread: threading.Thread | None = None
    self.on_hash = on_hash

  def start(self) -> None:
    self._thread = threading.Thread(target=self._loop, daemon=True)
    self._thread.start()

  def stop(self) -> None:
    self._stop.set()
    if self._thread:
      self._thread.join(timeout=5)

  def _loop(self) -> None:
    primary = self.config.primary
    if not primary:
      return
    prefix = f"{primary.wallet}.{primary.worker}".encode("utf-8")
    while not self._stop.is_set():
      nonce = random.randbytes(8)
      digest = hashlib.sha256(hashlib.sha256(prefix + nonce).digest()).hexdigest()
      self.stats.hashes += 1
      if self.on_hash:
        try:
          self.on_hash(nonce + digest.encode("ascii"))
        except Exception:
          pass
