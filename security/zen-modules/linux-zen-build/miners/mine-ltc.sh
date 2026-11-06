#!/usr/bin/env bash
# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot)
# LTC SOLO mining via Viabtc solo pool (supports wallet as username)
# GPU intensity set to ~50% (tune per GPU/SRBMiner version; override: --gpu-intensity N)

exec cpuminer --algo=scrypt \
  -o stratum+tcp://ltc.viabtc.io:3333 \
  -u solo:MQ3qudKtDzSmwg7tHUV7JZTXizLYBtzffj \
  -p x \
  --threads=6 \
  --retry-pause=10 \
  --cpu-affinity=0x555
