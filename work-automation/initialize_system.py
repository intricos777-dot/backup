#!/usr/bin/env python3
# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
"""
System initializer — sets up DB, templates, and verifies everything works.
Run once: python3 initialize_system.py

Includes: config validation, dependency checks, health verification,
          graceful error handling, and structured logging.
"""

import os
import sys
import sqlite3
import subprocess
import json
import signal
import logging
from datetime import datetime
from pathlib import Path

# ── Configuration ──────────────────────────────────────────────────────
WORK_DIR = Path("/home/livings/work-automation")
VENV_PYTHON = WORK_DIR / "venv" / "bin" / "python"
LOG_DIR = WORK_DIR / "logs"
DB_DIR = WORK_DIR / "db"
TEMPLATES_DIR = WORK_DIR / "templates"

LOG_FILE = LOG_DIR / "init.log"

# Required dependencies
REQUIRED_BINARIES = ["himalaya", "python3"]
REQUIRED_AGENT_SCRIPTS = [
    "work-notice-broker.py",
    "outreach-monitor.py",
    "agent_launcher.py",
    "process_notice.py",
    "generate_lead_list.py",
]

# ── Logging setup ──────────────────────────────────────────────────────
LOG_DIR.mkdir(parents=True, exist_ok=True)

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    handlers=[
        logging.FileHandler(LOG_FILE),
        logging.StreamHandler(sys.stdout),
    ],
)
log = logging.getLogger("initialize_system")

# ── State for graceful shutdown ────────────────────────────────────────
shutdown_requested = False

def signal_handler(signum, frame):
    """Handle SIGTERM/SIGINT for graceful shutdown."""
    sig_name = signal.Signals(signum).name
    log.info("Received %s, initiating graceful shutdown...", sig_name)
    global shutdown_requested
    shutdown_requested = True

signal.signal(signal.SIGTERM, signal_handler)
signal.signal(signal.SIGINT, signal_handler)

# ── Health check / self-diagnostic functions ───────────────────────────
def check_binary(binary: str) -> bool:
    """Check if a binary is available on PATH."""
    try:
        result = subprocess.run(
            ["which", binary],
            capture_output=True, text=True, timeout=5
        )
        if result.returncode == 0:
            log.debug("Binary found: %s", binary)
            return True
        log.warning("Binary not found: %s", binary)
        return False
    except Exception as e:
        log.error("Error checking binary %s: %s", binary, e)
        return False

def check_file(path: Path, description: str) -> bool:
    """Check if a file exists and is accessible."""
    if path.exists():
        log.debug("%s exists: %s", description, path)
        return True
    log.warning("%s NOT found: %s", description, path)
    return False

def validate_config() -> bool:
    """Validate all configuration at startup. Returns True if healthy."""
    log.info("Validating configuration...")
    errors = []
    warnings = []

    # Check venv
    if not VENV_PYTHON.exists():
        errors.append(f"venv python not found at {VENV_PYTHON}")
    else:
        log.info("venv OK: %s", VENV_PYTHON)

    # Check required directories
    for d in [LOG_DIR, DB_DIR, TEMPLATES_DIR]:
        d.mkdir(parents=True, exist_ok=True)
        log.debug("Directory ready: %s", d)

    # Check required binaries
    missing_binaries = []
    for binary in REQUIRED_BINARIES:
        if not check_binary(binary):
            missing_binaries.append(binary)
    if missing_binaries:
        errors.append(f"Missing binaries: {', '.join(missing_binaries)}")

    # Check required agent scripts
    missing_scripts = []
    for script in REQUIRED_AGENT_SCRIPTS:
        if not check_file(WORK_DIR / script, f"Agent script {script}"):
            missing_scripts.append(script)
    if missing_scripts:
        warnings.append(f"Missing agent scripts: {', '.join(missing_scripts)}")

    # Report results
    if warnings:
        for w in warnings:
            log.warning("Config warning: %s", w)

    if errors:
        for e in errors:
            log.error("Config error: %s", e)
        return False

    log.info("Configuration validation passed")
    return True

def check_himalaya_account() -> bool:
    """Verify Himalaya account access is working."""
    try:
        result = subprocess.run(
            ["himalaya", "account", "list"],
            capture_output=True, text=True, timeout=15
        )
        if result.returncode == 0:
            log.info("Himalaya account access OK: %s", result.stdout.strip())
            return True
        else:
            log.error("Himalaya account check failed: %s", result.stderr.strip())
            return False
    except FileNotFoundError:
        log.error("himalaya binary not found")
        return False
    except Exception as e:
        log.error("Himalaya check exception: %s", e)
        return False

def verify_database(schema: str, db_path: Path) -> bool:
    """Verify a database can be created/accessed and schema applied."""
    try:
        conn = sqlite3.connect(str(db_path))
        c = conn.cursor()
        c.execute(schema)
        conn.commit()
        conn.close()
        log.info("Database ready: %s", db_path)
        return True
    except Exception as e:
        log.error("Database setup failed for %s: %s", db_path, e)
        return False

def health_check() -> dict:
    """
    Run a comprehensive self-diagnostic and return status.
    Returns dict with 'healthy' bool and details.
    """
    result = {
        "timestamp": datetime.now().isoformat(),
        "healthy": True,
        "checks": {},
    }

    # Config validation
    result["checks"]["config"] = validate_config()
    if not result["checks"]["config"]:
        result["healthy"] = False

    # Himalaya access
    result["checks"]["himalaya"] = check_himalaya_account()
    if not result["checks"]["himalaya"]:
        result["healthy"] = False

    # Database checks
    work_notices_schema = """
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
    """
    outreach_schema = """
        CREATE TABLE IF NOT EXISTS outreach_jobs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            job_id TEXT UNIQUE,
            title TEXT,
            company TEXT,
            url TEXT,
            source TEXT,
            contacted_at TIMESTAMP,
            response TEXT,
            status TEXT DEFAULT 'pending',
            notes TEXT
        )
    """
    result["checks"]["work_notices_db"] = verify_database(
        work_notices_schema, DB_DIR / "work_notices.db"
    )
    result["checks"]["outreach_db"] = verify_database(
        outreach_schema, DB_DIR / "outreach.db"
    )

    if not all([result["checks"]["work_notices_db"], result["checks"]["outreach_db"]]):
        result["healthy"] = False

    # Template check
    templates = {
        "linkedin_job", "indeed_job", "cold_outreach", "follow_up", "auto_ack"
    }
    template_status = {}
    for name in templates:
        path = TEMPLATES_DIR / f"{name}.txt"
        template_status[name] = path.exists()
    result["checks"]["templates"] = template_status
    if not all(template_status.values()):
        result["healthy"] = False

    return result

# ── Main initialization ─────────────────────────────────────────────────
def main():
    log.info("=== System Initialization ===")

    # Validate config first
    if not validate_config():
        log.error("Configuration validation failed. Aborting.")
        sys.exit(1)

    # Health check summary
    health = health_check()
    if not health["healthy"]:
        log.warning("Health check found issues — see details above")
    else:
        log.info("Health check: ALL SYSTEMS OK")

    # Create default templates if missing
    templates = {
        "linkedin_job": """Subject: Your posting: {title} at {company}

Hi there,

I came across your posting for {title} at {company} and wanted to reach out directly.

I'm an AI automation engineer and freelance developer. I build AI agents, automate workflows, and ship production code.

I work fast, communicate clearly, and can start immediately. If this role is still open, I'd love to discuss how I can help.

intricos777@gmail.com""",
        "indeed_job": """Subject: Application: {title} — AI Automation & Development

Hi,

I'm writing about your {title} position. I'm an AI automation engineer and developer who builds AI agents, workflow automations, data pipelines, and custom software.

I'm comfortable working independently and delivering production-quality work on tight timelines.

intricos777@gmail.com""",
        "cold_outreach": """Subject: AI automation for {company}

Hi,

I specialize in building AI agents and automations that handle customer follow-up, lead qualification, document processing, and data tasks.

If this is something that would help {company}, I'd love to set up a quick chat.

intricos777@gmail.com""",
        "follow_up": """Subject: Re: {original_subject}

Hi,

Just following up on my previous message. If the role or project is still relevant, I'm available and ready to help.

Best,
Intricos
intricos777@gmail.com""",
        "auto_ack": """Thank you for your message. It's been received and is being processed. You'll hear back within 2-4 hours.

— Intricos Automation""",
    }

    for name, content in templates.items():
        path = TEMPLATES_DIR / f"{name}.txt"
        if not path.exists():
            path.write_text(content)
            log.info("Template created: %s.txt", name)
        else:
            log.debug("Template exists: %s.txt", name)

    # Make scripts executable
    scripts = [
        "work-notice-broker.py",
        "outreach-monitor.py",
        "agent_launcher.py",
        "process_notice.py",
        "generate_lead_list.py",
    ]
    for script in scripts:
        path = WORK_DIR / script
        if path.exists():
            os.chmod(path, 0o755)
            log.info("Made executable: %s", script)

    # Install systemd services (best-effort)
    services = [
        "work-notice-broker.service",
        "agent-launcher.service",
        "outreach-monitor.service",
    ]
    for svc_name in services:
        src = WORK_DIR / svc_name
        if src.exists():
            dest = Path(f"/etc/systemd/system/{svc_name}")
            try:
                subprocess.run(["sudo", "cp", str(src), str(dest)], check=True)
                subprocess.run(["sudo", "systemctl", "daemon-reload"], check=True)
                log.info("Service installed: %s", svc_name)
            except Exception as e:
                log.error("Failed to install %s: %s", svc_name, e)

    # Setup cron (best-effort)
    cron_path = WORK_DIR / "crontab.txt"
    if cron_path.exists():
        try:
            result = subprocess.run(["crontab", "-l"], capture_output=True, text=True)
            existing = result.stdout
        except Exception:
            existing = ""

        new_cron = cron_path.read_text()
        combined = existing + "\n" + new_cron
        subprocess.run(["crontab", "-"], input=combined, text=True, check=True)
        log.info("Crontab updated")
    else:
        log.warning("crontab.txt not found, skipping cron setup")

    log.info("=== Initialization Complete ===")
    log.info("Next steps:")
    log.info("1. Start services: sudo systemctl start work-notice-broker agent-launcher")
    log.info("2. Enable on boot: sudo systemctl enable work-notice-broker agent-launcher")
    log.info("3. Test: send an email to intricos777@gmail.com and watch logs")
    log.info("4. Check logs: tail -f /home/livings/work-automation/logs/*.log")

    # Print health summary
    if health["healthy"]:
        log.info("Health status: HEALTHY")
    else:
        log.warning("Health status: DEGRADED — review warnings above")

if __name__ == "__main__":
    main()
