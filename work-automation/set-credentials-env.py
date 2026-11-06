#!/usr/bin/env python3
# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
"""
set-credentials-env.py — Set Gmail app passwords from environment variables.
Usage:
  GMAIL_IMAP_PWD="your-16-char-imap-password" \
  GMAIL_SMTP_PWD="your-16-char-smtp-password" \
  python3 set-credentials-env.py

Generate app passwords at: https://myaccount.google.com/apppasswords
"""
import sys
import os
import subprocess

def main():
    imap_pwd = os.environ.get("GMAIL_IMAP_PWD", "").strip()
    smtp_pwd = os.environ.get("GMAIL_SMTP_PWD", "").strip()

    print("=" * 60)
    print("AI WORK SYSTEM — CREDENTIAL SETUP (ENV VAR METHOD)")
    print("=" * 60)

    if not imap_pwd:
        print("\nERROR: GMAIL_IMAP_PWD environment variable not set.")
        print("Usage:")
        print('  GMAIL_IMAP_PWD="xxxx xxxx xxxx xxxx" \\')
        print('  GMAIL_SMTP_PWD="yyyy yyyy yyyy yyyy" \\')
        print("  python3 set-credentials-env.py")
        sys.exit(1)

    if not smtp_pwd:
        print("\nERROR: GMAIL_SMTP_PWD environment variable not set.")
        sys.exit(1)

    if len(imap_pwd) < 8:
        print(f"\nERROR: IMAP password too short ({len(imap_pwd)} chars)")
        sys.exit(1)

    if len(smtp_pwd) < 8:
        print(f"\nERROR: SMTP password too short ({len(smtp_pwd)} chars)")
        sys.exit(1)

    print(f"IMAP password: {len(imap_pwd)} chars")
    print(f"SMTP password: {len(smtp_pwd)} chars")
    print("\nSaving to password store...")

    # Insert IMAP
    r = subprocess.run(
        ["/home/livings/.local/bin/pass", "insert", "--force", "email/intricos777-imap"],
        input=imap_pwd + "\n", capture_output=True, text=True, timeout=15
    )
    if r.returncode != 0:
        print(f"FAILED IMAP: {r.stderr.strip()[:100]}")
        sys.exit(1)
    print("  ✓ IMAP password saved")

    # Insert SMTP
    r = subprocess.run(
        ["/home/livings/.local/bin/pass", "insert", "--force", "email/intricos777-smtp"],
        input=smtp_pwd + "\n", capture_output=True, text=True, timeout=15
    )
    if r.returncode != 0:
        print(f"FAILED SMTP: {r.stderr.strip()[:100]}")
        sys.exit(1)
    print("  ✓ SMTP password saved")

    # Verify
    print("\nVerifying...")
    all_ok = True
    for label, key in [("IMAP", "email/intricos777-imap"), ("SMTP", "email/intricos777-smtp")]:
        r = subprocess.run(
            ["/home/livings/.local/bin/pass", "show", key],
            capture_output=True, text=True, timeout=10
        )
        if r.returncode != 0:
            print(f"  ✗ {label}: FAILED")
            all_ok = False
        else:
            length = len(r.stdout.strip())
            print(f"  ✓ {label}: verified ({length} chars)")

    if not all_ok:
        sys.exit(1)

    print("\n" + "=" * 60)
    print("CREDENTIALS SAVED SUCCESSFULLY")
    print("=" * 60)
    print("\nNext: Test the broker")
    print("  source venv/bin/activate")
    print("  timeout 20 python3 work-notice-broker.py")
    print("  tail -20 logs/work-notice-broker.log")

if __name__ == "__main__":
    main()
