# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
"""Satellite grid security service."""
from __future__ import annotations

from security.lin.scanner import LinScanner
from security.bde.bios import BdeBiometrics
from security.bios.attestation import measure_boot
from security.ids.intrusion import ChainIds
from security.access.policy import AccessPolicy
from security.audit.logger import AuditLogger
from security.crypto.keywrap import wrap_secret, unwrap_secret
from security.policy.chain_hardening import validate_chain_links, quarantine_rule

lin = LinScanner()
bde = BdeBiometrics()
ids = ChainIds()
audit = AuditLogger()
access = AccessPolicy()
