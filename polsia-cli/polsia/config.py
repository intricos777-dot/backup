# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
import json
import os
import secrets
from pathlib import Path
from typing import Any, Dict, Optional

import yaml
from cryptography.fernet import Fernet
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC

CONFIG_DIR = Path(os.getenv("POLSIA_CONFIG_DIR", Path.home() / ".config" / "polsia"))
CONFIG_FILE = CONFIG_DIR / "config.yaml"
DATA_DIR = Path(os.getenv("POLSIA_DATA_DIR", Path.home() / ".local" / "share" / "polsia"))
MEMORY_FILE = DATA_DIR / "memory.json"
REGISTRY_FILE = Path(os.getenv("POLSIA_REGISTRY", Path.home() / "Projects" / "polsia" / "registry.yaml"))
ACTIVE_FILE = CONFIG_DIR / "active.json"
KEY_FILE = CONFIG_DIR / ".key"

DEFAULT_CONFIG = {
    "llm": {
        "provider": "claude",
        "model": "claude-sonnet-4-20250514",
        "api_key": "",
    },
    "agents": {
        "orchestrator": {"enabled": True, "interval_minutes": 720},
        "social_media": {"enabled": True, "interval_minutes": 720},
        "competitor_research": {"enabled": True, "interval_minutes": 720},
        "email_outreach": {"enabled": True, "interval_minutes": 720},
        "ads_management": {"enabled": True, "interval_minutes": 720},
        "customer_support": {"enabled": True, "interval_minutes": 720},
        "code_generation": {"enabled": True, "interval_minutes": 720},
        "business_planning": {"enabled": True, "interval_minutes": 720},
        "finance": {"enabled": True, "interval_minutes": 720},
        "production": {"enabled": True, "interval_minutes": 720, "auto_advance": True, "advance_on_run": True, "target_oee": 0.78, "target_utilization": 0.85},
        "logistics": {"enabled": True, "interval_minutes": 720, "auto_dispatch": True, "auto_reorder": True, "min_stock_buffer": 1.5, "max_reorder_qty": 100},
    },
    "business": {
        "name": "",
        "description": "",
        "url": "",
        "target_audience": "",
    },
    "integrations": {
        "twitter": {"enabled": False, "api_key": "", "api_secret": ""},
        "sendgrid": {"enabled": False, "api_key": ""},
        "stripe": {"enabled": False, "api_key": ""},
        "github": {"enabled": False, "token": ""},
        "google_ads": {"enabled": False, "client_id": "", "client_secret": ""},
        "meta_ads": {"enabled": False, "access_token": ""},
    },
}

SENSITIVE_KEYS = {
    "llm.api_key",
    "integrations.twitter.api_key",
    "integrations.twitter.api_secret",
    "integrations.sendgrid.api_key",
    "integrations.stripe.api_key",
    "integrations.github.token",
    "integrations.google_ads.client_id",
    "integrations.google_ads.client_secret",
    "integrations.meta_ads.access_token",
}

def _get_or_create_key() -> bytes:
    """Get or create encryption key for sensitive config values"""
    CONFIG_DIR.mkdir(parents=True, exist_ok=True)
    if KEY_FILE.exists():
        return KEY_FILE.read_bytes()
    key = Fernet.generate_key()
    KEY_FILE.write_bytes(key)
    os.chmod(KEY_FILE, 0o600)
    return key

_cipher = None
def _get_cipher() -> Fernet:
    global _cipher
    if _cipher is None:
        _cipher = Fernet(_get_or_create_key())
    return _cipher

def _encrypt_value(value: str) -> str:
    if not value:
        return value
    return _get_cipher().encrypt(value.encode()).decode()

def _decrypt_value(value: str) -> str:
    if not value:
        return value
    try:
        return _get_cipher().decrypt(value.encode()).decode()
    except Exception:
        return value  # Return as-is if decryption fails (legacy unencrypted)

def _deep_encrypt(obj: Any, prefix: str = "") -> Any:
    if isinstance(obj, dict):
        result = {}
        for k, v in obj.items():
            full_key = f"{prefix}.{k}" if prefix else k
            if full_key in SENSITIVE_KEYS and isinstance(v, str):
                result[k] = _encrypt_value(v)
            else:
                result[k] = _deep_encrypt(v, full_key)
        return result
    return obj

def _deep_decrypt(obj: Any, prefix: str = "") -> Any:
    if isinstance(obj, dict):
        result = {}
        for k, v in obj.items():
            full_key = f"{prefix}.{k}" if prefix else k
            if full_key in SENSITIVE_KEYS and isinstance(v, str):
                result[k] = _decrypt_value(v)
            else:
                result[k] = _deep_decrypt(v, full_key)
        return result
    return obj

def load_config_legacy() -> Dict[str, Any]:
    CONFIG_DIR.mkdir(parents=True, exist_ok=True)
    DATA_DIR.mkdir(parents=True, exist_ok=True)

    if not CONFIG_FILE.exists():
        with open(CONFIG_FILE, "w") as f:
            yaml.dump(DEFAULT_CONFIG, f, default_flow_style=False)
        os.chmod(CONFIG_FILE, 0o600)
        return DEFAULT_CONFIG.copy()

    with open(CONFIG_FILE) as f:
        cfg = yaml.safe_load(f) or {}

    merged = DEFAULT_CONFIG.copy()
    deep_merge(merged, cfg)
    return _deep_decrypt(merged)

def deep_merge(base: Dict, override: Dict) -> None:
    for key, value in override.items():
        if key in base and isinstance(base[key], dict) and isinstance(value, dict):
            deep_merge(base[key], value)
        else:
            base[key] = value

def save_config(cfg: Dict[str, Any]) -> None:
    CONFIG_DIR.mkdir(parents=True, exist_ok=True)
    encrypted = _deep_encrypt(cfg)
    with open(CONFIG_FILE, "w") as f:
        yaml.dump(encrypted, f, default_flow_style=False)
    os.chmod(CONFIG_FILE, 0o600)

def load_registry() -> list:
    if not REGISTRY_FILE.exists():
        return []
    with open(REGISTRY_FILE) as f:
        data = yaml.safe_load(f) or {}
    return data.get("businesses", []) or []

def get_business(slug: str) -> Optional[Dict]:
    for b in load_registry():
        if b.get("name") == slug:
            return b
    return None

def set_active_business(slug: str) -> None:
    CONFIG_DIR.mkdir(parents=True, exist_ok=True)
    with open(ACTIVE_FILE, "w") as f:
        json.dump({"active": slug}, f)
    os.chmod(ACTIVE_FILE, 0o600)

def get_active_business() -> Optional[str]:
    if not ACTIVE_FILE.exists():
        return None
    try:
        with open(ACTIVE_FILE) as f:
            return json.load(f).get("active")
    except Exception:
        return None

def load_config(slug: Optional[str] = None) -> Dict[str, Any]:
    cfg = load_config_legacy()

    if slug is None:
        slug = get_active_business()

    if slug:
        entry = get_business(slug)
        if entry:
            cfg["business"].update({
                "name": entry.get("name", ""),
                "description": entry.get("description", ""),
                "url": "",
            })
            cfg["business"]["registry"] = {
                "category": entry.get("category", ""),
                "language": entry.get("language", ""),
                "path": entry.get("path", ""),
                "entrypoints": entry.get("entrypoints", []),
            }
    return cfg

def rotate_encryption_key() -> None:
    """Rotate the encryption key (re-encrypt all sensitive values)"""
    cfg = load_config_legacy()
    # Force re-encryption with new key
    if KEY_FILE.exists():
        KEY_FILE.unlink()
    save_config(cfg)