# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
"""Local-only Lia harness state model, derived from Prime Agent RLM runtime.

This is a vendored, hardened subset. It contains no network, auth, token,
host-request, or Jupyter dependencies. All state is local JSON only.
"""
from .harness import HarnessEntry, HarnessScope, HarnessState, RefinementEvent, get_harness_state

__all__ = ["HarnessEntry", "HarnessScope", "HarnessState", "RefinementEvent", "get_harness_state"]
