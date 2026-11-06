# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
"""Local CPU/GPU resource pool."""
from __future__ import annotations

import os
from dataclasses import dataclass, field, field
from typing import Sequence

@dataclass
class CpuResource:
  cores: int
  available: int

@dataclass
class GpuResource:
  name: str
  memory_mb: int
  available_memory_mb: int

@dataclass
class ResourcePool:
  cpu: CpuResource
  gpus: list[GpuResource] = field(default_factory=list)

  @staticmethod
  def from_local() -> "ResourcePool":
    cores = os.cpu_count() or 1
    return ResourcePool(cpu=CpuResource(cores=cores, available=cores), gpus=[])

  def total_compute(self) -> dict:
    return {
      "cpu_cores": self.cpu.cores,
      "gpu_count": len(self.gpus),
      "gpu_memory_mb": sum(g.memory_mb for g in self.gpus),
    }
