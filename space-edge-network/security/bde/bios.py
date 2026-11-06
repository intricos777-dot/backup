# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
"""BDE biometrics model for operator identity verification.

Biometric factors: fingerprint, face, iris, voice hash.
"""
from __future__ import annotations

import hashlib
import hmac
import os
from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Literal

Factor = Literal["fingerprint", "face", "iris", "voice"]

@dataclass
class BiometricTemplate:
  factor: Factor
  subject_id: str
  template_hash: str
  salt: str
  created_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))

class BdeBiometrics:
  def __init__(self, secret: bytes | None = None) -> None:
    self.secret = secret or os.urandom(32)

  def _hmac(self, payload: bytes) -> str:
    return hmac.new(self.secret, payload, hashlib.sha256).hexdigest()

  def enroll(self, subject_id: str, factor: Factor, sample: bytes) -> BiometricTemplate:
    salt = os.urandom(16).hex()
    template_hash = self._hmac(sample + salt.encode("utf-8") + subject_id.encode("utf-8"))
    return BiometricTemplate(factor=factor, subject_id=subject_id, template_hash=template_hash, salt=salt)

  def verify(self, template: BiometricTemplate, sample: bytes) -> bool:
    expected = self._hmac(sample + template.salt.encode("utf-8") + template.subject_id.encode("utf-8"))
    return hmac.compare_digest(expected, template.template_hash)

  def export(self, template: BiometricTemplate) -> dict:
    return {
      "factor": template.factor,
      "subject_id": template.subject_id,
      "template_hash": template.template_hash,
      "salt": template.salt,
      "created_at": template.created_at.isoformat(),
    }
