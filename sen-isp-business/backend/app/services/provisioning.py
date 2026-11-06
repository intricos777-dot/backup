# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
"""Post-payment customer provisioning automation."""
from __future__ import annotations

import os
from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Literal

@dataclass
class CustomerAccount:
  id: str
  email: str
  plan: Literal["residential", "professional", "enterprise"]
  status: str = "pending"
  edge_config_path: str | None = None
  provisioned_at: datetime | None = None

class ProvisioningService:
  def __init__(self, config_dir: str | None = None) -> None:
    self.config_dir = config_dir or os.environ.get("SEN_PROVISION_DIR", "/tmp/sen-provision")
    self.accounts: dict[str, CustomerAccount] = {}

  def create_account(self, customer_id: str, email: str, plan: str) -> CustomerAccount:
    acct = CustomerAccount(id=customer_id, email=email, plan=plan)
    self.accounts[customer_id] = acct
    return acct

  def provision(self, customer_id: str) -> CustomerAccount:
    acct = self.accounts.get(customer_id)
    if not acct:
      raise KeyError(f"customer {customer_id} not found")
    acct.status = "provisioned"
    acct.provisioned_at = datetime.now(timezone.utc)
    return acct
