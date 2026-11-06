#!/usr/bin/env python3
# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
"""
seed_test_notice.py — Send a test email to the broker for end-to-end verification.
"""
import subprocess
import json

EMAIL = "intricos777@gmail.com"
TEST_SUBJECT = "TEST: AI automation inquiry for my business"
TEST_BODY = """Hi,

I'm looking for someone to build an AI agent that handles customer support for my online store. About 50-100 queries per day. Can you help?

Thanks,
Test Client"""

message = f"""From: {EMAIL}
To: {EMAIL}
Subject: {TEST_SUBJECT}

{TEST_BODY}"""

result = subprocess.run(
    ["himalaya", "message", "send"],
    input=message,
    capture_output=True, text=True, timeout=30
)

if result.returncode == 0:
    print("TEST EMAIL SENT SUCCESSFULLY")
    print(f"Check your inbox — the broker should auto-respond within 30s")
    print(f"Broker logs: /home/livings/work-automation/logs/work-notice-broker.log")
else:
    print(f"SEND FAILED: {result.stderr}")

# Also verify the broker is running
result2 = subprocess.run(
    ["systemctl", "is-active", "work-notice-broker"],
    capture_output=True, text=True
)
print(f"Broker service status: {result2.stdout.strip()}")
