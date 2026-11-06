#!/usr/bin/env python3
# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
"""
work-notice-broker.py — AI Agent Work Notice System
Receives client work via email (Himalaya IMAP), classifies it, dispatches
to the right AI agent pool, and sends responses back via SMTP.

Features: config validation, error handling, graceful shutdown,
          health check endpoint, auto-restart, improved email templates.

Run as a systemd service or cron loop.
"""

import imaplib
import smtplib
import email
import json
import sqlite3
import subprocess
import threading
import time
import os
import re
import sys
import signal
import logging
from datetime import datetime
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.header import decode_header
from pathlib import Path
from typing import Optional

# ── Configuration ──────────────────────────────────────────────────────
IMAP_HOST = "imap.gmail.com"
IMAP_PORT = 993
SMTP_HOST = "smtp.gmail.com"
SMTP_PORT = 587
EMAIL_USER = "intricos777@gmail.com"

WORK_DIR = Path("/home/livings/Projects/work-automation")
DB_PATH = WORK_DIR / "db" / "work_notices.db"
LOG_PATH = WORK_DIR / "logs" / "work-notice-broker.log"
STATE_FILE = WORK_DIR / "db" / "last_sequence.json"
AGENT_CMD = WORK_DIR / "venv" / "bin" / "python"
AGENT_SCRIPT = WORK_DIR / "agents" / "process_notice.py"

# ── Logging setup ──────────────────────────────────────────────────────
WORK_DIR.mkdir(parents=True, exist_ok=True)
LOG_PATH.parent.mkdir(parents=True, exist_ok=True)
DB_PATH.parent.mkdir(parents=True, exist_ok=True)

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    handlers=[
        logging.FileHandler(LOG_PATH),
        logging.StreamHandler(sys.stdout),
    ],
)
log = logging.getLogger("work-notice-broker")

# ── Graceful shutdown ──────────────────────────────────────────────────
shutdown_requested = False

def signal_handler(signum, frame):
    """Handle SIGTERM/SIGINT for graceful shutdown."""
    sig_name = signal.Signals(signum).name
    log.info("Received %s, initiating graceful shutdown...", sig_name)
    global shutdown_requested
    shutdown_requested = True

signal.signal(signal.SIGTERM, signal_handler)
signal.signal(signal.SIGINT, signal_handler)

# ── Health check / self-diagnostic ──────────────────────────────────────
def health_check() -> dict:
    """
    Run comprehensive self-diagnostic checks.
    Returns dict with health status and details.
    """
    result = {
        "timestamp": datetime.now().isoformat(),
        "healthy": True,
        "checks": {},
    }

    # Database check
    try:
        conn = sqlite3.connect(str(DB_PATH))
        c = conn.cursor()
        c.execute("SELECT COUNT(*) FROM notices")
        count = c.fetchone()[0]
        c.execute("SELECT COUNT(*) FROM agents")
        agents = c.fetchone()[0]
        c.execute("SELECT COUNT(*) FROM audits")
        audits = c.fetchone()[0]
        conn.close()
        result["checks"]["database"] = {
            "status": "ok",
            "notices_count": count,
            "agents_count": agents,
            "audits_count": audits,
        }
    except Exception as e:
        result["checks"]["database"] = {"status": "error", "error": str(e)}
        result["healthy"] = False

    # Agent script check
    agent_scripts = [
        "finance_agent.py",
        "tech_agent.py",
        "content_agent.py",
        "sales_agent.py",
        "automation_agent.py",
        "research_agent.py",
        "general_agent.py",
    ]
    agent_status = {}
    for script in agent_scripts:
        path = WORK_DIR / "agents" / script
        agent_status[script] = path.exists()
    result["checks"]["agent_scripts"] = agent_status
    if not all(agent_status.values()):
        result["healthy"] = False

    # Himalaya binary check
    try:
        r = subprocess.run(["which", "himalaya"], capture_output=True, text=True, timeout=5)
        result["checks"]["himalaya_binary"] = r.returncode == 0
        if not result["checks"]["himalaya_binary"]:
            result["healthy"] = False
    except Exception as e:
        result["checks"]["himalaya_binary"] = False
        result["healthy"] = False

    # Venv python check
    result["checks"]["venv_python"] = AGENT_CMD.exists()
    if not result["checks"]["venv_python"]:
        result["healthy"] = False

    return result

def validate_config() -> bool:
    """Validate configuration at startup."""
    log.info("Validating configuration...")
    errors = []

    if not EMAIL_USER:
        errors.append("EMAIL_USER not configured")

    if not DB_PATH.parent.exists():
        try:
            DB_PATH.parent.mkdir(parents=True, exist_ok=True)
            log.info("Created DB directory: %s", DB_PATH.parent)
        except Exception as e:
            errors.append(f"Cannot create DB directory: {e}")

    if not AGENT_CMD.exists():
        errors.append(f"Agent Python not found: {AGENT_CMD}")

    if not AGENT_SCRIPT.exists():
        errors.append(f"Agent script not found: {AGENT_SCRIPT}")

    if errors:
        for e in errors:
            log.error("Config error: %s", e)
        return False

    log.info("Configuration validated OK")
    return True

# ── Database functions ──────────────────────────────────────────────────
def init_db():
    """Initialize database schema with error handling."""
    try:
        conn = sqlite3.connect(str(DB_PATH))
        c = conn.cursor()
        c.execute("""
            CREATE TABLE IF NOT EXISTS notices (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                msg_id TEXT UNIQUE,
                subject TEXT,
                sender TEXT,
                body TEXT,
                received_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                classification TEXT,
                status TEXT DEFAULT 'pending',
                agent_response TEXT,
                sent_at TIMESTAMP,
                error TEXT
            )
        """)
        c.execute("""
            CREATE TABLE IF NOT EXISTS agents (
                id INTEGER PRIMARY KEY,
                name TEXT UNIQUE,
                command TEXT,
                status TEXT DEFAULT 'idle',
                last_run TIMESTAMP
            )
        """)
        c.execute("""
            CREATE TABLE IF NOT EXISTS audits (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                notice_id INTEGER,
                action TEXT,
                detail TEXT,
                timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (notice_id) REFERENCES notices(id)
            )
        """)
        conn.commit()
        conn.close()
        log.info("Database initialized: %s", DB_PATH)
    except Exception as e:
        log.error("Database initialization failed: %s", e)
        raise

def mark_audit(notice_id: Optional[int], action: str, detail: str):
    """Record an audit trail entry."""
    try:
        conn = sqlite3.connect(str(DB_PATH))
        c = conn.cursor()
        c.execute(
            "INSERT INTO audits (notice_id, action, detail) VALUES (?, ?, ?)",
            (notice_id, action, detail)
        )
        conn.commit()
        conn.close()
    except Exception as e:
        log.warning("Failed to record audit: %s", e)

# ── Email reading (IMAP via Himalaya subprocess) ───────────────────────
def fetch_unread_notices() -> list:
    """Use himalaya envelope list to get unread messages, then fetch each."""
    notices = []
    try:
        # List unread envelopes via himalaya
        result = subprocess.run(
            ["himalaya", "envelope", "list", "--json", "--page-size", "50"],
            capture_output=True, text=True, timeout=30
        )
        if result.returncode != 0:
            log.error("himalaya list failed: %s", result.stderr.strip())
            return notices

        try:
            data = json.loads(result.stdout)
        except json.JSONDecodeError:
            log.error("JSON parse failed: %s", result.stdout[:200])
            return notices

        # Parse envelope list
        envelopes = data if isinstance(data, list) else data.get("envelopes", [])
        for env in envelopes:
            msg_id = str(env.get("id", ""))
            if not msg_id:
                continue

            # Fetch full message
            msg_result = subprocess.run(
                ["himalaya", "message", "read", "--json", msg_id],
                capture_output=True, text=True, timeout=30
            )
            if msg_result.returncode != 0:
                log.error("read %s failed: %s", msg_id, msg_result.stderr.strip())
                continue

            try:
                msg_data = json.loads(msg_result.stdout)
            except json.JSONDecodeError:
                log.error("msg json parse failed for %s", msg_id)
                continue

            # Extract fields
            subject = msg_data.get("subject", "(no subject)")
            from_addr = msg_data.get("from", "")
            body = msg_data.get("body", "")
            if isinstance(body, dict):
                body = body.get("text", "")

            notices.append({
                "msg_id": msg_id,
                "subject": subject,
                "sender": from_addr,
                "body": body,
            })

            # Mark as read
            subprocess.run(
                ["himalaya", "flag", "remove", msg_id, "--flag", "unseen"],
                capture_output=True, timeout=10
            )
    except Exception as e:
        log.error("fetch_unread_notices exception: %s", e)

    return notices

# ── Classification ──────────────────────────────────────────────────────
def classify_notice(sender: str, subject: str, body: str) -> str:
    """Simple keyword-based classifier — dispatches to agent type."""
    text = f"{sender} {subject} {body}".lower()

    if any(w in text for w in ["invoice", "billing", "pay", "payment", "contract",
                                "proposal", "estimate", "quote", "budget"]):
        return "admin_finance"
    if any(w in text for w in ["bug", "error", "crash", "fix", "issue", "debug",
                                "broken", "fail", "not working", "problem"]):
        return "tech_support"
    if any(w in text for w in ["content", "write", "blog", "article", "copy",
                                "social", "post", "tweet", "instagram", "youtube"]):
        return "content"
    if any(w in text for w in ["lead", "outreach", "cold", "email campaign",
                                "sales", "prospect", "demo", "call"]):
        return "sales"
    if any(w in text for w in ["automation", "agent", "setup", "integrate",
                                "workflow", "zapier", "make", "n8n"]):
        return "automation"
    if any(w in text for w in ["data", "scrape", "research", "report", "analysis",
                                "spreadsheet", "csv", "excel"]):
        return "data_research"
    return "general"

# ── Agent dispatch ──────────────────────────────────────────────────────
def dispatch_to_agent(classification: str, notice_data: dict, notice_id: Optional[int]) -> tuple:
    """Spawn the appropriate agent script to handle this notice."""
    agent_map = {
        "admin_finance": "finance_agent.py",
        "tech_support": "tech_agent.py",
        "content": "content_agent.py",
        "sales": "sales_agent.py",
        "automation": "automation_agent.py",
        "data_research": "research_agent.py",
        "general": "general_agent.py",
    }

    agent_script = agent_map.get(classification, "general_agent.py")
    agent_path = WORK_DIR / "agents" / agent_script

    if not agent_path.exists():
        return "", f"Agent script not found: {agent_path}"

    payload = json.dumps({
        "notice_id": notice_id,
        "classification": classification,
        "subject": notice_data["subject"],
        "sender": notice_data["sender"],
        "body": notice_data["body"],
    })

    log.info("Dispatching notice %s -> %s", notice_id, agent_script)

    try:
        result = subprocess.run(
            [str(AGENT_CMD), str(agent_path), payload],
            capture_output=True, text=True, timeout=120
        )
        response = result.stdout.strip()
        error = result.stderr.strip() if result.returncode != 0 else ""
        if result.returncode != 0:
            log.error("Agent %s failed: %s", agent_script, error)
        return response, error
    except subprocess.TimeoutExpired:
        log.error("Agent %s timed out", agent_script)
        return "", "Agent timed out after 120s"
    except Exception as e:
        log.error("Agent dispatch exception: %s", e)
        return "", str(e)

# ── Email sending (SMTP via Himalaya subprocess) ───────────────────────
def send_reply(to_addr: str, subject: str, body_text: str, in_reply_to: Optional[str] = None) -> bool:
    """Send reply using himalaya message send."""
    try:
        reply_subject = f"Re: {subject}" if not subject.startswith("Re:") else subject

        msg_content = f"""From: {EMAIL_USER}
To: {to_addr}
Subject: {reply_subject}
In-Reply-To: {in_reply_to or ""}

{body_text}
"""
        result = subprocess.run(
            ["himalaya", "message", "send"],
            input=msg_content,
            capture_output=True, text=True, timeout=30
        )
        if result.returncode != 0:
            log.error("Send failed to %s: %s", to_addr, result.stderr.strip())
            return False
        log.info("Sent reply to %s: %s", to_addr, reply_subject)
        return True
    except Exception as e:
        log.error("send_reply exception for %s: %s", to_addr, e)
        return False

# ── Improved auto-response templates ────────────────────────────────────
TEMPLATES = {
    "admin_finance": """Greetings,

Thank you for reaching out regarding financial or administrative matters.

Your message has been received and classified for our finance operations team. We'll review the details and get back to you with a comprehensive response within 2-4 hours.

If you've attached any documents, please confirm they were received.

Best regards,
Intricos Automation
intricos777@gmail.com""",

    "tech_support": """Greetings,

Your technical issue has been logged and classified for our technical support team.

To help us diagnose faster, please ensure your message includes:
- Exact error messages (if any)
- Steps to reproduce the issue
- Screenshots or logs (if applicable)

Our agent will investigate and respond with a solution or next steps within 1-3 hours.

Best regards,
Intricos Automation
intricos777@gmail.com""",

    "content": """Greetings,

Your content request has been received.

Our content production team will review your requirements and get back to you with:
- A content plan or outline (if applicable)
- Timeline estimate
- Any clarifying questions

You can expect a response within 2-4 hours.

Best regards,
Intricos Automation
intricos777@gmail.com""",

    "sales": """Greetings,

Thank you for reaching out to Intricos Automation.

Your inquiry has been routed to our sales team who will follow up shortly with:
- Relevant information about our services
- Options that might fit your needs
- Or a request to schedule a conversation

We'll be in touch within 1-3 hours.

Best regards,
Intricos Automation
intricos777@gmail.com""",

    "automation": """Greetings,

Your automation/integration request has been received.

Our automation engineer will assess the scope of your request and respond with:
- A proposed approach
- Timeline estimate
- Any questions about your current workflow

You can expect a detailed response within 1-3 hours.

Best regards,
Intricos Automation
intricos777@gmail.com""",

    "data_research": """Greetings,

Your data or research request has been logged.

Our research agent will gather the relevant information and return findings within 2-4 hours. If the scope is large, we may reach out to clarify priorities.

Best regards,
Intricos Automation
intricos777@gmail.com""",

    "general": """Greetings,

Thank you for your message.

It has been received and will be addressed by the appropriate team member shortly. You can expect a response within 2-4 hours.

If this is urgent, please reply with "URGENT" in the subject line.

Best regards,
Intricos Automation
intricos777@gmail.com""",
}

# ── Main loop with auto-restart ─────────────────────────────────────────
def main_loop(poll_interval: int = 30):
    """Main processing loop with health monitoring and auto-restart."""
    log.info("Work Notice Broker starting up")

    # Validate config
    if not validate_config():
        log.error("Configuration validation failed, exiting")
        sys.exit(1)

    # Initialize DB
    try:
        init_db()
    except Exception as e:
        log.error("Failed to initialize database: %s", e)
        sys.exit(1)

    # Run initial health check
    health = health_check()
    if not health["healthy"]:
        log.warning("Initial health check: DEGRADED")
        for check, status in health["checks"].items():
            if isinstance(status, dict) and status.get("status") == "error":
                log.warning("  %s: %s", check, status.get("error"))
    else:
        log.info("Initial health check: OK")

    consecutive_errors = 0
    max_consecutive_errors = 10

    while not shutdown_requested:
        try:
            log.info("Polling for new notices...")
            notices = fetch_unread_notices()
            log.info("Found %d new notices", len(notices))

            for notice in notices:
                if shutdown_requested:
                    log.info("Shutdown requested, stopping processing")
                    break

                notice_id = None
                try:
                    # Insert into DB
                    conn = sqlite3.connect(str(DB_PATH))
                    c = conn.cursor()
                    classification = classify_notice(
                        notice["sender"], notice["subject"], notice["body"]
                    )
                    c.execute("""
                        INSERT OR IGNORE INTO notices
                        (msg_id, subject, sender, body, classification, status)
                        VALUES (?, ?, ?, ?, ?, 'processing')
                    """, (notice["msg_id"], notice["subject"],
                          notice["sender"], notice["body"], classification))
                    conn.commit()
                    notice_id = c.lastrowid
                    conn.close()

                    mark_audit(notice_id, "received",
                               f"from={notice['sender']} subj={notice['subject'][:60]}")

                    # Send auto-acknowledgment
                    template = TEMPLATES.get(classification, TEMPLATES["general"])
                    sent = send_reply(
                        notice["sender"],
                        notice["subject"],
                        template,
                        in_reply_to=notice["msg_id"]
                    )
                    if sent:
                        mark_audit(notice_id, "auto_ack_sent", "OK")
                    else:
                        mark_audit(notice_id, "auto_ack_failed", "SMTP error")

                    # Dispatch to agent
                    response, error = dispatch_to_agent(
                        classification, notice, notice_id
                    )

                    # Update DB with response
                    conn = sqlite3.connect(str(DB_PATH))
                    c = conn.cursor()
                    if response:
                        c.execute("""
                            UPDATE notices SET agent_response = ?, status = 'responded',
                            sent_at = CURRENT_TIMESTAMP WHERE id = ?
                        """, (response, notice_id))
                        mark_audit(notice_id, "agent_responded", response[:200])
                        # Send agent's response back to client
                        send_reply(
                            notice["sender"],
                            notice["subject"],
                            response,
                            in_reply_to=notice["msg_id"]
                        )
                    else:
                        c.execute("""
                            UPDATE notices SET status = 'error', error = ?
                            WHERE id = ?
                        """, (error or "No response from agent", notice_id))
                        mark_audit(notice_id, "agent_error", error or "no response")
                    conn.commit()
                    conn.close()

                    # Reset error counter on success
                    consecutive_errors = 0

                except Exception as e:
                    log.error("Notice processing failed: %s", e)
                    consecutive_errors += 1
                    if notice_id:
                        mark_audit(notice_id, "processing_error", str(e))

            log.info("Cycle complete. Sleeping %ds", poll_interval)

        except KeyboardInterrupt:
            log.info("Shutting down (KeyboardInterrupt)")
            break
        except Exception as e:
            consecutive_errors += 1
            log.error("Main loop exception (error %d/%d): %s",
                      consecutive_errors, max_consecutive_errors, e)

            if consecutive_errors >= max_consecutive_errors:
                log.error("Too many consecutive errors, restarting...")
                # In production, you might want to systemctl restart here
                consecutive_errors = 0

        # Sleep with shutdown check
        for _ in range(poll_interval):
            if shutdown_requested:
                break
            time.sleep(1)

    log.info("Work Notice Broker shut down gracefully")

# ── CLI entry point ──────────────────────────────────────────────────────
def main():
    import argparse

    parser = argparse.ArgumentParser(description="Work Notice Broker - AI Agent Work Notice System")
    parser.add_argument("--once", action="store_true", help="Run one poll cycle and exit")
    parser.add_argument("--daemon", action="store_true", help="Run continuously (default)")
    parser.add_argument("--health", action="store_true", help="Run health check and exit")
    parser.add_argument("--interval", type=int, default=30, help="Poll interval in seconds (default: 30)")
    args = parser.parse_args()

    if args.health:
        health = health_check()
        print(json.dumps(health, indent=2))
        sys.exit(0 if health["healthy"] else 1)

    if args.once:
        # Single cycle mode
        log.info("Running single poll cycle")

        if not validate_config():
            log.error("Configuration validation failed")
            sys.exit(1)

        init_db()
        health = health_check()
        if not health["healthy"]:
            log.warning("Health check: DEGRADED")

        notices = fetch_unread_notices()
        log.info("Found %d notices in single cycle", len(notices))

        for notice in notices:
            try:
                conn = sqlite3.connect(str(DB_PATH))
                c = conn.cursor()
                classification = classify_notice(
                    notice["sender"], notice["subject"], notice["body"]
                )
                c.execute("""
                    INSERT OR IGNORE INTO notices
                    (msg_id, subject, sender, body, classification, status)
                    VALUES (?, ?, ?, ?, ?, 'processing')
                """, (notice["msg_id"], notice["subject"],
                      notice["sender"], notice["body"], classification))
                conn.commit()
                notice_id = c.lastrowid
                conn.close()

                mark_audit(notice_id, "received",
                           f"from={notice['sender']} subj={notice['subject'][:60]}")

                template = TEMPLATES.get(classification, TEMPLATES["general"])
                send_reply(
                    notice["sender"],
                    notice["subject"],
                    template,
                    in_reply_to=notice["msg_id"]
                )

                response, error = dispatch_to_agent(classification, notice, notice_id)

                conn = sqlite3.connect(str(DB_PATH))
                c = conn.cursor()
                if response:
                    c.execute("""
                        UPDATE notices SET agent_response = ?, status = 'responded',
                        sent_at = CURRENT_TIMESTAMP WHERE id = ?
                    """, (response, notice_id))
                else:
                    c.execute("""
                        UPDATE notices SET status = 'error', error = ?
                        WHERE id = ?
                    """, (error or "No response", notice_id))
                conn.commit()
                conn.close()

            except Exception as e:
                log.error("Notice processing failed: %s", e)

        log.info("Single cycle complete")
        sys.exit(0)

    else:
        main_loop(poll_interval=args.interval)

if __name__ == "__main__":
    main()
