# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
"""CUDA BTC mining controller stub.

This is a software controller model. It does not ship a miner binary.
Wire it to your actual CUDA miner via RPC/CLI if/when available.
"""
from __future__ import annotations

import os
from dataclasses import dataclass
from typing import Callable

@dataclass
class CudaMinerConfig:
  coin: str
  wallet: str
  worker: str = "gpu-edge"
  device_index: int = 0
  rpc_url: str | None = None

@dataclass
class CudaMinerStats:
  coin: str
  worker: str
  gpu_util: float = 0.0
  accepted: int = 0
  rejected: int = 0

class CudaMiningController:
  def __init__(self, config: CudaMinerConfig, on_submit: Callable[[bytes], None] | None = None) -> None:
    self.config = config
    self.stats = CudaMinerStats(coin=config.coin, worker=config.worker)
    self.on_submit = on_submit

  def attach(self) -> None:
    # placeholder: probe CUDA device, connect to pool/wallet
    self.stats.gpu_util = 1.0

  def detach(self) -> None:
    self.stats.gpu_util = 0.0
