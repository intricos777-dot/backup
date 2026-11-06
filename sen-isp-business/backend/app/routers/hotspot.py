# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
from fastapi import APIRouter, Header, HTTPException
from pydantic import BaseModel
from typing import Literal
import os
import subprocess
from pathlib import Path
from app.auth import require_admin

router = APIRouter()


class HotspotStatus(BaseModel):
  enabled: bool
  ssid: str
  interface: str
  password: str | None = None


def _nmcli(*args: str) -> tuple[str, str, int]:
  p = subprocess.run(["nmcli", *args], capture_output=True, text=True)
  return p.stdout.strip(), p.stderr.strip(), p.returncode


def _hotspot_password() -> str:
  pwd = os.environ.get("SEN_ISP_HOTSPOT_PASSWORD")
  if not pwd:
    raise RuntimeError("Set SEN_ISP_HOTSPOT_PASSWORD to enable hotspot")
  return pwd


@router.get("/hotspot/status", response_model=HotspotStatus)
async def hotspot_status(authorization: str | None = Header(default=None)):
  require_admin(authorization)
  wifi = "wlo1"
  out, _, rc = _nmcli("-t", "-f", "DEVICE,TYPE,STATE", "device")
  conn_name = "Living_Sin_Hotspot"
  enabled = False
  for line in out.splitlines():
    parts = [p.strip() for p in line.split(":")]
    if len(parts) >= 3 and parts[0] == wifi and parts[2] == "connected":
      out2, _, rc2 = _nmcli("-t", "-f", "GENERAL.CONNECTION", "device", "show", wifi)
      if rc2 == 0 and out2 == conn_name:
        enabled = True
  out3, _, rc3 = _nmcli(
    "-t", "-f", "802-11-wireless.ssid,wifi-sec.psk", "connection", "show", conn_name
  )
  ssid = conn_name
  psk = None
  for line in out3.splitlines():
    if line.startswith("802-11-wireless.ssid:"):
      ssid = line.split(":", 1)[1]
    elif line.startswith("wifi-sec.psk:"):
      psk = line.split(":", 1)[1]
  return HotspotStatus(enabled=enabled, ssid=ssid, interface=wifi, password=None)


@router.post("/hotspot/enable")
async def hotspot_enable(authorization: str | None = Header(default=None)):
  require_admin(authorization)
  wifi = "wlo1"
  conn_name = "Living_Sin_Hotspot"
  password = _hotspot_password()
  _nmcli("device", "wifi", " hotspot", "ifname", wifi, "ssid", conn_name, "password", password)
  return {"ok": True, "ssid": conn_name, "interface": wifi}


@router.post("/hotspot/disable")
async def hotspot_disable(authorization: str | None = Header(default=None)):
  require_admin(authorization)
  wifi = "wlo1"
  conn_name = "Living_Sin_Hotspot"
  _nmcli("connection", "down", conn_name)
  return {"ok": True}
