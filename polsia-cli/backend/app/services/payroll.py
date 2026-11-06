# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
def estimate_shift_pay(shift_hours: float, base_hourly: float) -> float:
  return shift_hours * base_hourly

def estimate_incident_bonus(priority: int, resolved: bool) -> float:
  if not resolved:
    return 0.0
  return {1: 25.0, 2: 50.0, 3: 100.0, 4: 200.0, 5: 500.0}.get(priority, 0.0)
