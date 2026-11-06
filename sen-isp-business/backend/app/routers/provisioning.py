# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
from fastapi import APIRouter
from pydantic import BaseModel
from typing import Literal

router = APIRouter()

class CreateAccount(BaseModel):
  customer_id: str
  email: str
  plan: Literal["residential", "professional", "enterprise"]

DB: dict[str, "CustomerAccount"] = {}
svc = None

def get_service():
  global svc
  if svc is None:
    from app.services.provisioning import ProvisioningService
    svc = ProvisioningService()
  return svc

@router.post("/accounts")
async def create_account(req: CreateAccount):
  svc = get_service()
  acct = svc.create_account(req.customer_id, req.email, req.plan)
  DB[req.customer_id] = acct
  return acct

@router.post("/accounts/{customer_id}/provision")
async def provision(customer_id: str):
  svc = get_service()
  acct = svc.provision(customer_id)
  return acct
