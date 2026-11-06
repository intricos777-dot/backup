#!/usr/bin/env python3
# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
"""
Void Bridge Token Generator
Generates and securely manages void bridge authentication tokens.
"""

import os
import base64
import hashlib
import secrets
import argparse
import json
from pathlib import Path
from cryptography.fernet import Fernet
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
def generate_secure_token(length_bytes: int = 24) -> str:
    """Generate a cryptographically secure random token."""
    random_bytes = secrets.token_bytes(length_bytes)
    return base64.urlsafe_b64encode(random_bytes).decode('utf-8').rstrip('=')
def derive_key_from_password(password: str, salt: bytes) -> bytes:
    """Derive encryption key from password using PBKDF2."""
    kdf = PBKDF2HMAC(
        algorithm=hashes.SHA256(),
        length=32,
        salt=salt,
        iterations=100000,
    )
    return kdf.derive(password.encode())
def load_or_create_encryption_key(key_file: str = ".void_bridge_key") -> Fernet:
    """Load existing encryption key or create new one."""
    key_path = Path.home() / key_file
    if key_path.exists():
        with open(key_path, 'rb') as f:
            encrypted_key = f.read()
        salt = encrypted_key[:16]
        encrypted_data = encrypted_key[16:]
        password = os.environ.get("VOID_BRIDGE_MASTER_PASSWORD")
        if not password:
            print("ERROR: VOID_BRIDGE_MASTER_PASSWORD environment variable not set")
            exit(1)
        key = derive_key_from_password(password, salt)
        fernet = Fernet(base64.urlsafe_b64encode(key))
        return fernet
    else:
        password = os.environ.get("VOID_BRIDGE_MASTER_PASSWORD")
        if not password:
            print("ERROR: VOID_BRIDGE_MASTER_PASSWORD environment variable not set for key generation")
            exit(1)
        salt = secrets.token_bytes(16)
        key = derive_key_from_password(password, salt)
        key_path.write_bytes(salt + base64.urlsafe_b64encode(key))
        return Fernet(base64.urlsafe_b64encode(key))
def encrypt_token(token: str, fernet: Fernet) -> str:
    """Encrypt a token for storage."""
    encrypted = fernet.encrypt(token.encode())
    return base64.urlsafe_b64encode(encrypted).decode('utf-8')
def decrypt_token(encrypted_token: str, fernet: Fernet) -> str:
    """Decrypt a stored token."""
    encrypted_data = base64.urlsafe_b64decode(encrypted_token.encode('utf-8'))
    decrypted = fernet.decrypt(encrypted_data)
    return decrypted.decode('utf-8')
def store_token(token: str, storage_file: str = ".void_bridge_tokens.json") -> None:
    """Store encrypted token in JSON file."""
    storage_path = Path.home() / storage_file
    fernet = load_or_create_encryption_key()
    
    storage_data = {}
    if storage_path.exists():
        with open(storage_path, 'r') as f:
            storage_data = json.load(f)
    
    storage_data["token"] = encrypt_token(token, fernet)
    storage_data["created_at"] = str(secrets.token_bytes(8))
    
    with open(storage_path, 'w') as f:
        json.dump(storage_data, f, indent=2)
    
    print(f"Token stored securely in {storage_path}")
def retrieve_token(storage_file: str = ".void_bridge_tokens.json") -> str:
    """Retrieve decrypted token from storage."""
    storage_path = Path.home() / storage_file
    if not storage_path.exists():
        print(f"ERROR: Token storage file not found: {storage_path}")
        print("Run 'void_bridge_token --generate' to create a new token first.")
        exit(1)
    
    with open(storage_path, 'r') as f:
        storage_data = json.load(f)
    
    if "token" not in storage_data:
        print("ERROR: No token found in storage file")
        exit(1)
    
    fernet = load_or_create_encryption_key()
    token = decrypt_token(storage_data["token"], fernet)
    
    return token
def verify_token_integrity(token: str) -> bool:
    """Verify token format and strength."""
    if not token or len(token) < 32:
        return False
    
    try:
        decoded = base64.urlsafe_b64decode(token + '==')
        return len(decoded) >= 24
    except:
        return False
def print_token_preview(token: str) -> None:
    """Print a preview of the token (showing first and last 4 chars)."""
    if len(token) <= 8:
        print(f"Token: {token}")
    else:
        preview = f"{token[:4]}...{token[-4:]}"
        print(f"Token preview: {preview}")
        print(f"Full token length: {len(token)} characters")
def main():
    parser = argparse.ArgumentParser(
        description="Void Bridge Token Generator",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  void_bridge_token --generate                    Generate and store a new token
  void_bridge_token --retrieve                    Retrieve existing token
  void_bridge_token --verify                      Verify token integrity
  void_bridge_token --show                        Show token (use with caution)

Security Notes:
  - Store VOID_BRIDGE_MASTER_PASSWORD in environment for encryption
  - Tokens are encrypted before storage
  - Never share the master password or tokens
        """.strip()
    )
    
    parser.add_argument("--generate", action="store_true",
                      help="Generate a new secure token and store it")
    parser.add_argument("--retrieve", action="store_true",
                      help="Retrieve existing token from storage")
    parser.add_argument("--verify", action="store_true",
                      help="Verify token integrity")
    parser.add_argument("--show", action="store_true",
                      help="Show stored token (dangerous - only use in trusted environments)")
    parser.add_argument("--length", type=int, default=24,
                      help="Token length in bytes (default: 24)")
    parser.add_argument("--export-env", action="store_true",
                      help="Export token as environment variable for shell")
    parser.add_argument("--storage-file", default=".void_bridge_tokens.json",
                      help="Storage file for tokens (default: .void_bridge_tokens.json)")
    parser.add_argument("--key-file", default=".void_bridge_key",
                      help="Encryption key file (default: .void_bridge_key)")
    
    args = parser.parse_args()
    
    if not any([args.generate, args.retrieve, args.verify, args.show]):
        parser.print_help()
        return
    
    try:
        if args.generate:
            print("Generating secure void bridge token...")
            token = generate_secure_token(args.length)
            
            if not verify_token_integrity(token):
                print("ERROR: Generated token failed integrity check")
                exit(1)
            
            store_token(token, args.storage_file)
            print_token_preview(token)
            
        elif args.retrieve:
            print("Retrieving stored token...")
            token = retrieve_token(args.storage_file)
            print_token_preview(token)
            
            if verify_token_integrity(token):
                print("✓ Token integrity verified")
            else:
                print("⚠ Token integrity check failed")
                
        elif args.verify:
            if args.export_env:
                token = os.environ.get("VOID_BRIDGE_TOKEN")
                if not token:
                    print("ERROR: VOID_BRIDGE_TOKEN environment variable not set")
                    exit(1)
            else:
                token = retrieve_token(args.storage_file)
            
            if verify_token_integrity(token):
                print("✓ Token integrity verified")
                print_token_preview(token)
            else:
                print("ERROR: Token integrity check failed")
                exit(1)
                
        elif args.show:
            print("⚠️  WARNING: This will display the full token in plaintext!")
            print("Only use this in trusted, secure environments.")
            print("Press Ctrl+C to cancel or wait 5 seconds to continue...")
            
            try:
                import time
                time.sleep(5)
            except KeyboardInterrupt:
                print("\nCancelled. Token not displayed.")
                return
            
            token = retrieve_token(args.storage_file)
            print("\n" + "="*60)
            print(f"VOID_BRIDGE_TOKEN={token}")
            print("="*60)
            print("\n⚠️  IMPORTANT: Copy the token immediately!")
            print("⚠️  The token above is now in your terminal buffer.")
            print("⚠️  Delete this output after use.")
            
        if args.export_env:
            if args.export_env:
                print("\nTo export token to shell environment:")
                print(f"export VOID_BRIDGE_TOKEN={token}")
                
    except Exception as e:
        print(f"ERROR: {e}")
        exit(1)
if __name__ == "__main__":
    main()
