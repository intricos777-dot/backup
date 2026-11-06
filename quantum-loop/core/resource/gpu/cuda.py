# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
"""Local GPU discovery + CUDA job stub."""
from __future__ import annotations

import os
from dataclasses import dataclass, field
from typing import Sequence

@dataclass
class GpuDevice:
  index: int
  name: str
  memory_mb: int
  available: bool = True

@dataclass
class CudaPool:
  devices: list[GpuDevice] = field(default_factory=list)

  @staticmethod
  def from_local() -> "CudaPool":
    devices: list[GpuDevice] = []
    if os.environ.get("CUDA_VISIBLE_DEVICES") is not None:
      devices.append(GpuDevice(index=0, name="cuda-virtual", memory_mb=0, available=True))
    return CudaPool(devices=devices)

  def reserve(self, device_index: int, memory_mb: int) -> bool:
    for d in self.devices:
      if d.index == device_index and d.available and d.memory_mb >= memory_mb:
        d.available = False
        return True
    return False
