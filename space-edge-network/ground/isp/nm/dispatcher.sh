#!/usr/bin/env bash
# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
# NetworkManager dispatcher hook for Earthnet auto-connect.
# Activates only when no other active ISP connection exists.
# Install to /etc/NetworkManager/dispatcher.d/99-earthnet-auto-connect

INTERFACE="$1"
STATUS="$2"

# Only act on loopback/unmanaged events or global connectivity checks
if [[ "$INTERFACE" != "lo" ]]; then
  exit 0
fi

if [[ "$STATUS" != "up" ]]; then
  exit 0
fi

# Check if there is already an active non-bridge, non-docker, non-loopback connection
ACTIVE=$(nmcli -t -f DEVICE,TYPE,STATE dev status 2>/dev/null | awk -F: '$3=="connected" && $2!="bridge" && $2!="docker" && $1!="lo" {print $1}' | head -n1)

if [[ -n "$ACTIVE" ]]; then
  logger -t earthnet "Active ISP found on $ACTIVE, skipping Earthnet auto-connect"
  exit 0
fi

# No active ISP found — attempt Earthnet edge connect
logger -t earthnet "No active ISP detected, attempting Earthnet edge connect"
EDGE_CLIENT="/opt/sen/ground/isp/edge/earthnet-edge"
CONFIG="${SEN_EDGE_CONFIG:-/etc/sen/edge-config.json}"

if [[ -x "$EDGE_CLIENT" ]]; then
  "$EDGE_CLIENT" --config "$CONFIG" --auto-connect >> /var/log/earthnet-edge.log 2>&1 || true
else
  logger -t earthnet "Earthnet edge client not installed at $EDGE_CLIENT"
fi
