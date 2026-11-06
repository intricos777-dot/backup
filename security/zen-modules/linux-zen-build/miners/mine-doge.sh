#!/usr/bin/env bash
# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot)
# DOGE mining - cpuminer (scrypt)
# CPU set to 50% (6/12 cores). Adjust --threads / --cpu-affinity together.

exec cpuminer --algo=scrypt \
  -o stratum+tcp://scrypt.mine.zpool.ca:3433 \
  -u Dai6AHB6D4M152PWjnHNFF8v.worker1 \
  -p c=DOGE \
  --threads=6 \
  --retry-pause=10 \
  --cpu-affinity=0x3F
