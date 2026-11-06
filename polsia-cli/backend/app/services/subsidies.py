# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
def eligible_programs(town_size: str, incident_count: int) -> list[str]:
  programs = []
  if town_size.lower() in {"rural", "remote"}:
    programs.append("rural-response-access")
  if incident_count >= 50:
    programs.append("high-volume-response")
  return programs
