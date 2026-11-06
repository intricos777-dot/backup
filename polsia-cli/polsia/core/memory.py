# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
import json
import os
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional

from cryptography.fernet import Fernet
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC


class EncryptedMemory:
    """Encrypted memory store with automatic encryption/decryption"""
    
    def __init__(self, path: Path, passphrase: Optional[str] = None):
        self.path = path
        self._data: Dict[str, Any] = {}
        self._cipher: Optional[Fernet] = None
        self._passphrase = passphrase or os.getenv("POLSIA_MEMORY_PASSPHRASE")
        self._load()

    def _derive_key(self, passphrase: str, salt: bytes) -> bytes:
        kdf = PBKDF2HMAC(
            algorithm=hashes.SHA256(),
            length=32,
            salt=salt,
            iterations=600000,
        )
        return kdf.derive(passphrase.encode())

    def _get_or_create_cipher(self) -> Fernet:
        if self._cipher:
            return self._cipher
        
        if not self._passphrase:
            raise ValueError("Memory passphrase required. Set POLSIA_MEMORY_PASSPHRASE env var.")
        
        # Use a fixed salt for the key file (stored separately)
        key_file = self.path.with_suffix(".key")
        if key_file.exists():
            salt = key_file.read_bytes()[:16]
        else:
            salt = os.urandom(16)
            key_file.write_bytes(salt + os.urandom(16))  # Store salt + random padding
            os.chmod(key_file, 0o600)
        
        key = self._derive_key(self._passphrase, salt)
        self._cipher = Fernet(key)
        return self._cipher

    def _load(self) -> None:
        if not self.path.exists():
            return
        
        try:
            cipher = self._get_or_create_cipher()
            encrypted_data = self.path.read_bytes()
            decrypted = cipher.decrypt(encrypted_data)
            self._data = json.loads(decrypted.decode())
        except Exception as e:
            # If decryption fails, start fresh (don't expose error details)
            self._data = {}

    def _save(self) -> None:
        cipher = self._get_or_create_cipher()
        self.path.parent.mkdir(parents=True, exist_ok=True)
        encrypted = cipher.encrypt(json.dumps(self._data, separators=(',', ':')).encode())
        # Write atomically
        tmp_path = self.path.with_suffix(".tmp")
        tmp_path.write_bytes(encrypted)
        os.chmod(tmp_path, 0o600)
        tmp_path.replace(self.path)
        os.chmod(self.path, 0o600)

    def get(self, key: str, default: Any = None) -> Any:
        return self._data.get(key, default)

    def set(self, key: str, value: Any) -> None:
        self._data[key] = value
        self._save()

    def append(self, key: str, value: Any) -> None:
        if key not in self._data:
            self._data[key] = []
        self._data[key].append(value)
        self._save()

    def log_event(self, agent: str, event: str, details: Optional[Dict] = None) -> None:
        entry = {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "agent": agent,
            "event": event,
            "details": details or {},
        }
        self.append("events", entry)

    def get_agent_state(self, agent: str) -> Dict:
        return self.get(f"agent_state.{agent}", {})

    def set_agent_state(self, agent: str, state: Dict) -> None:
        self.set(f"agent_state.{agent}", state)

    def get_business_context(self) -> str:
        profile = self.get("business_profile", {})
        recent = self.get("events", [])[-10:] if self.get("events") else []
        ctx = "Business Profile:\n"
        for k, v in profile.items():
            if k not in {"api_key", "api_secret", "token", "access_token"}:
                ctx += f"  {k}: {v}\n"
        ctx += f"\nRecent Events ({len(recent)}):\n"
        for e in recent:
            ctx += f"  [{e['timestamp'][:19]}] {e['agent']}: {e['event']}\n"
        return ctx

    def rotate_key(self, new_passphrase: str) -> None:
        """Rotate encryption key with new passphrase"""
        old_data = self._data.copy()
        self._passphrase = new_passphrase
        self._cipher = None
        
        # Remove old key file
        key_file = self.path.with_suffix(".key")
        if key_file.exists():
            key_file.unlink()
        
        # Re-encrypt with new key
        self._data = old_data
        self._save()


# Backward compatibility alias
Memory = EncryptedMemory