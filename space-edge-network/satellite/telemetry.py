# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
"""Telemetry collection and health-check endpoint model."""
from __future__ import annotations
from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Sequence

@dataclass
class TelemetrySample:
  satellite_id: str
  battery: float = 1.0
  temperature: float = 20.0
  signal: float = 1.0
  cpu: float = 0.2
  mining_hashes: int = 0
  backup_chunks: int = 0
  chain_hops: int = 1
  timestamp: datetime = field(default_factory=lambda: datetime.now(timezone.utc))

  def to_subsystem_readings(self) -> list:
    return [
      SubsystemReading(name="power", ok=self.battery > 0.2, detail=f"{self.battery:.2f}"),
      SubsystemReading(name="thermal", ok=0.0 < self.temperature < 120.0, detail=f"{self.temperature:.1f}C"),
      SubsystemReading(name="comms", ok=self.signal > 0.1, detail=f"{self.signal:.2f}"),
      SubsystemReading(name="cpu", ok=self.cpu < 0.95, detail=f"{self.cpu:.2f}"),
      SubsystemReading(name="mining_worker", ok=True, detail=f"hashes={self.mining_hashes}"),
      SubsystemReading(name="backup_store", ok=self.backup_chunks >= 0, detail=f"chunks={self.backup_chunks}"),
      SubsystemReading(name="chain_relay", ok=self.chain_hops >= 1, detail=f"hops={self.chain_hops}"),
    ]

@dataclass
class SubsystemReading:
  name: str
  ok: bool
  detail: str = ""
