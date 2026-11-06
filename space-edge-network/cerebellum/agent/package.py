# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
"""Cerebellum agent package format.

Each agent is a versioned bundle with runtime metadata and optional model weights.
"""
from __future__ import annotations

import hashlib
import json
import os
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Sequence

@dataclass
class AgentManifest:
  agent_id: str
  name: str
  version: str
  description: str
  entrypoint: str
  runtime: str = "python"
  permissions: list[str] = field(default_factory=list)
  tags: list[str] = field(default_factory=list)
  created_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))
  checksum: str = ""

  def compute_checksum(self) -> str:
    payload = json.dumps({
      "agent_id": self.agent_id,
      "name": self.name,
      "version": self.version,
      "entrypoint": self.entrypoint,
      "runtime": self.runtime,
    }, sort_keys=True)
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()

@dataclass
class AgentPackage:
  manifest: AgentManifest
  files: dict[str, bytes] = field(default_factory=dict)

  def add_file(self, path: str, data: bytes) -> None:
    self.files[path] = data

  def finalize(self) -> None:
    self.manifest.checksum = self.manifest.compute_checksum()

  def to_dict(self) -> dict:
    return {
      "manifest": {
        "agent_id": self.manifest.agent_id,
        "name": self.manifest.name,
        "version": self.manifest.version,
        "description": self.manifest.description,
        "entrypoint": self.manifest.entrypoint,
        "runtime": self.manifest.runtime,
        "permissions": self.manifest.permissions,
        "tags": self.manifest.tags,
        "created_at": self.manifest.created_at.isoformat(),
        "checksum": self.manifest.checksum,
      },
      "files": list(self.files.keys()),
    }
