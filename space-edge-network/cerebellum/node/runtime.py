# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
"""Lightweight satellite node runtime for cerebellum agents."""
from __future__ import annotations

import importlib.util
import json
import os
import sys
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

@dataclass
class NodeRuntime:
  node_id: str
  satellite_id: str
  chain_id: str
  storage_root: Path
  loaded_agents: dict[str, Any] = field(default_factory=dict)

  def install(self, package: "AgentPackage") -> None:
    dest = self.storage_root / package.manifest.agent_id / package.manifest.version
    dest.mkdir(parents=True, exist_ok=True)
    manifest_path = dest / "manifest.json"
    manifest_path.write_text(json.dumps(package.to_dict(), indent=2), encoding="utf-8")
    for rel, data in package.files.items():
      (dest / rel).write_bytes(data)
    agent_dir = str(dest)
    if agent_dir not in sys.path:
      sys.path.insert(0, agent_dir)

  def load(self, agent_id: str, version: str = "latest") -> Any | None:
    dest = self.storage_root / agent_id / version
    manifest_path = dest / "manifest.json"
    if not manifest_path.exists():
      return None
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    entrypoint = manifest["manifest"]["entrypoint"]
    entry_path = dest / entrypoint
    if not entry_path.exists():
      return None
    spec = importlib.util.spec_from_file_location(f"cerebellum_{agent_id}", str(entry_path))
    if spec is None or spec.loader is None:
      return None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    self.loaded_agents[agent_id] = module
    return module

  def call(self, agent_id: str, fn: str, *args: Any, **kwargs: Any) -> Any:
    module = self.loaded_agents.get(agent_id)
    if module is None:
      raise RuntimeError(f"agent {agent_id} not loaded")
    method = getattr(module, fn, None)
    if not callable(method):
      raise RuntimeError(f"agent {agent_id} missing {fn}")
    return method(*args, **kwargs)
