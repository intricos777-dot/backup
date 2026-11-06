#!/bin/bash
# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
# RVN SOLO mining via SRBMiner - Kawpow (Ravencoin)
# Using 2miners solo pool
# GPU intensity set to ~50% (tune per GPU/SRBMiner version; override: --gpu-intensity N)

SRBMINER="${SRBMINER:-$(command -v SRBMiner-MULTI 2>/dev/null || echo /home/sin/Projects/srbminer/SRBMiner-MULTI)}"
exec "$SRBMINER" \
  --algorithm kawpow \
  --gpu-id 0 \
  --gpu-intensity 13 \
  --disable-cpu \
  --pool stratum+tcp://rvn.2miners.com:6060 \
  --wallet WALLET_RVN_REDACTED \
  --password solo \
  --api-enable \
  --api-port 21550
