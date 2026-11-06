#!/usr/bin/env python3
# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
"""
set-credentials.py — Set Gmail app passwords for the AI work system.

This script writes credentials to the password store so himalaya can use them.
Run: source venv/bin/activate && python3 set-credentials.py

It will ask for the two Gmail app passwords (IMAP and SMTP).
Generate them at: https://myaccount.google.com/apppasswords
"""
import sys
import os

# Add venv to path
sys.path.insert(0, '/home/livings/work-automation')
os.chdir('/home/livings/work-automation')

def main():
    print("=" * 60)
    print("AI WORK SYSTEM — CREDENTIAL SETUP")
    print("=" * 60)
    print()
    print("This sets up your Gmail app passwords so the AI agent system")
    print("can read your inbox and send replies automatically.")
    print()
    print("YOU NEED TWO APP PASSWORDS from Google:")
    print("  1. Go to: https://myaccount.google.com/apppasswords")
    print("  2. Select 'Mail' as the app, 'Other' as the device")
    print("  3. Name it 'intricos777-imap' and copy the 16-char password")
    print("  4. Repeat for 'intricos777-smtp'")
    print()
    print("Your regular Gmail password will NOT work — you need app passwords")
    print("because 2-factor auth is enabled on your account.")
    print()

    # Read passwords from environment variables (for automation) or prompt
    imap_pwd = os.environ.get("GMAIL_IMAP_PWD")
    smtp_pwd = os.environ.get("GMAIL_SMTP_PWD")

    if not imap_pwd:
        import getpass
        try:
            imap_pwd = getpass.getpass("Enter IMAP app password (16 chars): ")
        except (EOFError, IOError):
            print("ERROR: Cannot read password in this terminal.")
            print("Set the GMAIL_IMAP_PWD environment variable instead.")
            sys.exit(1)

    if not smtp_pwd:
        import getpass
        try:
            smtp_pwd = getpass.getpass("Enter SMTP app password (16 chars): ")
        except (EOFError, IOError):
            print("ERROR: Cannot read password in this terminal.")
            print("Set the GMAIL_SMTP_PWD environment variable instead.")
            sys.exit(1)

    # Validate
    if len(imap_pwd) < 8:
        print(f"\nERROR: IMAP password too short ({len(imap_pwd)} chars). Should be 16.")
        print("Check you copied the full app password.")
        sys.exit(1)

    if len(smtp_pwd) < 8:
        print(f"\nERROR: SMTP password too short ({len(smtp_pwd)} chars). Should be 16.")
        sys.exit(1)

    print(f"\nIMAP password: {len(imap_pwd)} chars ✓")
    print(f"SMTP password: {len(smtp_pwd)} chars ✓")

    # Insert into pass store
    print("\nSaving to password store...")

    r = subprocess.run(
        ["/home/livings/.local/bin/pass", "insert", "--force", "email/intricos777-imap"],
        input=imap_pwd + "\n", capture_output=True, text=True, timeout=15
    )
    if r.returncode != 0:
        print(f"FAILED to save IMAP password: {r.stderr.strip()}")
        sys.exit(1)
    print("  ✓ IMAP password saved")

    r = subprocess.run(
        ["/home/livings/.local/bin/pass", "insert", "--force", "email/intricos777-smtp"],
        input=smtp_pwd + "\n", capture_output=True, text=True, timeout=15
    )
    if r.returncode != 0:
        print(f"FAILED to save SMTP password: {r.stderr.strip()}")
        sys.exit(1)
    print("  ✓ SMTP password saved")

    # Verify
    print("\nVerifying passwords...")
    for label, key in [("IMAP", "email/intricos777-imap"), ("SMTP", "email/intricos777-smtp")]:
        r = subprocess.run(
            ["/home/livings/.local/bin/pass", "show", key],
            capture_output=True, text=True, timeout=10
        )
        if r.returncode != 0:
            print(f"  ✗ {label} password verification FAILED")
            sys.exit(1)
        length = len(r.stdout.strip())
        print(f"  ✓ {label} password verified ({length} chars)")

    print("\n" + "=" * 60)
    print("CREDENTIALS SAVED SUCCESSFULLY")
    print("=" * 60)
    print()
    print("Now test the system:")
    print("  1. Run: source venv/bin/activate && python3 work-notice-broker.py")
    print("     (let it run for 30 seconds, then Ctrl+C)")
    print("  2. Check logs: tail -20 logs/work-notice-broker.log")
    print("  3. If successful, start the service:")
    print("     sudo systemctl start work-notice-broker agent-launcher")
    print("     sudo systemctl enable work-notice-broker agent-launcher")
    print()

if __name__ == "__main__":
    import subprocess
    main()
