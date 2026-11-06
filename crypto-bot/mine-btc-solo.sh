#!/bin/bash
# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
# BTC Solo Miner - CPU mining to solo.ckpool.org
# Address: 33oBrFCtn7SvqULsERymwtwmM8mXSrgcd9

exec /usr/bin/cpuminer \
  --algo=sha256d \
  --url=stratum+tcp://solo.ckpool.org:3333 \
  --user=33oBrFCtn7SvqULsERymwtwmM8mXSrgcd9 \
  --pass=x \
  --threads=4 \
  --retry-pause=10 \
  --cpu-affinity=0xF