#!/usr/bin/env python3
# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
"""
pass_emulator.py — Password store for himalaya auth commands.
Encrypts passwords with Fernet symmetric encryption (AES-128-CBC + HMAC).
No GPG secret key required — works in headless environments.

Usage (matches himalaya config .cmd expectations):
  pass init <gpg-key-id>          # initializes store (key-id ignored, kept for compat)
  pass insert email/intricos777-imap   # reads password from stdin
  pass show email/intricos777-imap     # prints password to stdout
"""
import os
import sys
import json
import getpass

try:
    from cryptography.fernet import Fernet
except ImportError:
    # Fallback: install via venv
    import subprocess
    subprocess.run([sys.executable, "-m", "pip", "install", "cryptography"],
                   capture_output=True, timeout=60)
    from cryptography.fernet import Fernet

STORE_DIR = os.path.expanduser("~/.password-store")
KEY_FILE = os.path.join(STORE_DIR, ".fernet-key")

def ensure_store():
    os.makedirs(STORE_DIR, exist_ok=True)

def load_or_create_key():
    """Load existing Fernet key or generate a new one."""
    if os.path.exists(KEY_FILE):
        with open(KEY_FILE, "rb") as f:
            return f.read()
    # Generate new key
    key = Fernet.generate_key()
    with open(KEY_FILE, "wb") as f:
        f.write(key)
    os.chmod(KEY_FILE, 0o600)
    return key

def cmd_init(key_id=None):
    """Initialize the password store. key_id is ignored (kept for himalaya compat)."""
    ensure_store()
    key = load_or_create_key()
    print(f"Password store initialized. Fernet key stored in {KEY_FILE}")
    print(f"Store directory: {STORE_DIR}")

def cmd_insert(path, force=False, password=None, multiline=False):
    """Insert a password at the given path."""
    ensure_store()
    # Find the actual path argument (skip options)
    clean_path = path.lstrip("-")
    full_path = os.path.join(STORE_DIR, clean_path + ".gpg")
    os.makedirs(os.path.dirname(full_path) if os.path.dirname(full_path) != STORE_DIR else STORE_DIR, exist_ok=True)

    if os.path.exists(full_path) and not force:
        print(f"Password for {clean_path} already exists. Use --force to overwrite.", file=sys.stderr)
        sys.exit(1)

    if password is None:
        if multiline:
            password = sys.stdin.read().rstrip("\n")
        else:
            password = getpass.getpass(prompt="Enter password: ")

    if not password:
        print("Empty password, aborting", file=sys.stderr)
        sys.exit(1)

    key = load_or_create_key()
    f = Fernet(key)
    encrypted = f.encrypt(password.encode())

    with open(full_path, "wb") as fh:
        fh.write(encrypted)
    os.chmod(full_path, 0o600)
    print(f"Password for {clean_path} saved")

def cmd_show(path, all_lines=False):
    """Show a password. Prints to stdout (what himalaya's .cmd expects)."""
    ensure_store()
    clean_path = path.lstrip("-")
    full_path = os.path.join(STORE_DIR, clean_path + ".gpg")
    if not os.path.exists(full_path):
        print(f"No password for {clean_path}", file=sys.stderr)
        sys.exit(1)

    key = load_or_create_key()
    f = Fernet(key)

    with open(full_path, "rb") as fh:
        encrypted = fh.read()

    try:
        decrypted = f.decrypt(encrypted).decode()
    except Exception as e:
        print(f"Decryption failed: {e}", file=sys.stderr)
        sys.exit(1)

    if all_lines:
        for line in decrypted.splitlines():
            print(line)
    else:
        print(decrypted)

def cmd_list():
    """List all stored passwords."""
    ensure_store()
    found = []
    for root, dirs, files in os.walk(STORE_DIR):
        for fname in files:
            if fname.endswith(".gpg"):
                full = os.path.join(root, fname)
                rel = os.path.relpath(full, STORE_DIR)
                name = rel[:-4]  # strip .gpg
                found.append(name)
    found.sort()
    for name in found:
        print(name)

def cmd_remove(path):
    """Remove a password from the store."""
    ensure_store()
    clean_path = path.lstrip("-")
    full_path = os.path.join(STORE_DIR, clean_path + ".gpg")
    if not os.path.exists(full_path):
        print(f"No password for {clean_path}", file=sys.stderr)
        sys.exit(1)
    os.unlink(full_path)
    print(f"Password for {clean_path} removed")

def main():
    if len(sys.argv) < 2:
        print("Usage: pass <command> [args...]", file=sys.stderr)
        sys.exit(1)

    cmd = sys.argv[1]
    args = sys.argv[2:]

    if cmd == "init":
        key_id = None
        for i, a in enumerate(args):
            if a == "--path" and i+1 < len(args):
                key_id = args[i+1]
        cmd_init(key_id)
    elif cmd == "insert":
        path = None
        force = False
        multiline = False
        for a in args:
            if a.startswith("-"):
                if a in ("--force", "-f"):
                    force = True
                elif a in ("--multiline", "-m"):
                    multiline = True
            elif path is None:
                path = a
        if not path:
            print("Usage: pass insert <path>", file=sys.stderr)
            sys.exit(1)
        password = None
        cmd_insert(path, force=force, password=password, multiline=multiline)
    elif cmd == "show":
        path = args[0] if args else None
        all_lines = "--all" in args
        if not path:
            print("Usage: pass show <path>", file=sys.stderr)
            sys.exit(1)
        cmd_show(path, all_lines=all_lines)
    elif cmd == "ls" or cmd == "list":
        cmd_list()
    elif cmd == "rm" or cmd == "remove" or cmd == "delete":
        path = args[0] if args else None
        if not path:
            print("Usage: pass rm <path>", file=sys.stderr)
            sys.exit(1)
        cmd_remove(path)
    else:
        print(f"Unknown command: {cmd}", file=sys.stderr)
        sys.exit(1)

if __name__ == "__main__":
    main()
