#!/usr/bin/env python3
# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
"""
system_status.py — Comprehensive health check and status report
for the entire AI work automation system.

Can be used as a standalone diagnostic tool or integrated into
monitoring systems. Returns structured JSON for machine consumption
and human-readable output for terminal use.

Usage:
  python3 system_status.py              # Human-readable report
  python3 system_status.py --json       # JSON output for monitoring
  python3 system_status.py --health     # Exit-code health check (0=ok, 1=degraded)
"""

import subprocess
import sqlite3
import os
import sys
import json
import signal
from datetime import datetime, timedelta
from pathlib import Path

# ── Configuration ──────────────────────────────────────────────────────
WORK_DIR = Path("/home/livings/work-automation")
DB_PATH = WORK_DIR / "db" / "work_notices.db"
OUTREACH_DB = WORK_DIR / "db" / "outreach.db"
LOG_DIR = WORK_DIR / "logs"
AGENT_DIR = WORK_DIR / "agents"
VENV_PYTHON = WORK_DIR / "venv" / "bin" / "python"

# ── Helper functions ────────────────────────────────────────────────────
def run(cmd, timeout=10):
    """Run a command and return (stdout, returncode)."""
    try:
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
        return r.stdout.strip(), r.returncode
    except subprocess.TimeoutExpired:
        return "TIMEOUT", 124
    except FileNotFoundError:
        return "NOT_FOUND", 127
    except Exception as e:
        return str(e), 1

def check_service(service_name: str) -> dict:
    """Check systemd service status."""
    out, rc = run(["systemctl", "is-active", service_name])
    return {
        "name": service_name,
        "active": out == "active",
        "status": out,
        "returncode": rc,
    }

def check_process_running(cmd_pattern: str) -> bool:
    """Check if a process matching pattern is running."""
    out, rc = run(["pgrep", "-f", cmd_pattern])
    return rc == 0 and bool(out)

def check_file(path: Path) -> dict:
    """Check file existence and metadata."""
    if not path.exists():
        return {"exists": False, "error": "File not found"}
    try:
        stat = path.stat()
        return {
            "exists": True,
            "size": stat.st_size,
            "modified": datetime.fromtimestamp(stat.st_mtime).isoformat(),
            "readable": os.access(path, os.R_OK),
        }
    except Exception as e:
        return {"exists": True, "error": str(e)}

def check_database(db_path: Path) -> dict:
    """Check database health and return stats."""
    if not db_path.exists():
        return {"status": "missing", "error": "Database file not found"}

    try:
        conn = sqlite3.connect(str(db_path))
        c = conn.cursor()

        # Get table info
        c.execute("SELECT name FROM sqlite_master WHERE type='table'")
        tables = [row[0] for row in c.fetchall()]

        # Get row counts
        counts = {}
        for table in tables:
            try:
                c.execute(f"SELECT COUNT(*) FROM {table}")
                counts[table] = c.fetchone()[0]
            except Exception:
                counts[table] = "error"

        # Check for recent entries (last 24h)
        recent_count = 0
        if "notices" in tables:
            since = (datetime.now() - timedelta(hours=24)).isoformat()
            c.execute("SELECT COUNT(*) FROM notices WHERE received_at > ?", (since,))
            recent_count = c.fetchone()[0]

        conn.close()
        return {
            "status": "ok",
            "tables": tables,
            "counts": counts,
            "recent_notices_24h": recent_count,
        }
    except Exception as e:
        return {"status": "error", "error": str(e)}

def check_himalaya() -> dict:
    """Check Himalaya CLI availability and account access."""
    result = {"binary": False, "accounts": [], "error": None}

    # Check binary
    out, rc = run(["which", "himalaya"])
    result["binary"] = rc == 0

    if result["binary"]:
        # Check accounts
        out, rc = run(["himalaya", "account", "list"], timeout=15)
        if rc == 0:
            result["accounts"] = [a.strip() for a in out.split("\n") if a.strip()]
        else:
            result["error"] = out[:200] if out else "Unknown error"

    return result

def check_venv() -> dict:
    """Check virtual environment status."""
    result = {"exists": VENV_PYTHON.exists(), "python": None}

    if result["exists"]:
        out, rc = run([str(VENV_PYTHON), "--version"])
        result["python"] = out if rc == 0 else "version check failed"

    return result

def health_check() -> dict:
    """
    Run comprehensive health check across all system components.
    Returns structured health status.
    """
    result = {
        "timestamp": datetime.now().isoformat(),
        "healthy": True,
        "components": {},
    }

    # 1. Database checks
    result["components"]["work_notices_db"] = check_database(DB_PATH)
    result["components"]["outreach_db"] = check_database(OUTREACH_DB)

    if result["components"]["work_notices_db"].get("status") != "ok":
        result["healthy"] = False
    if result["components"]["outreach_db"].get("status") != "ok":
        result["healthy"] = False

    # 2. Service checks
    services = {
        "work-notice-broker": check_service("work-notice-broker"),
        "agent-launcher": check_service("agent-launcher"),
        "outreach-monitor": check_service("outreach-monitor"),
    }
    result["components"]["services"] = services

    active_services = sum(1 for s in services.values() if s["active"])
    if active_services == 0:
        result["healthy"] = False

    # 3. Process checks
    processes = {
        "work-notice-broker": check_process_running("work-notice-broker"),
        "outreach-monitor": check_process_running("outreach-monitor"),
        "agent-launcher": check_process_running("agent_launcher"),
    }
    result["components"]["processes"] = processes

    # 4. Binary checks
    result["components"]["himalaya"] = check_himalaya()
    if not result["components"]["himalaya"]["binary"]:
        result["healthy"] = False

    # 5. Venv check
    result["components"]["venv"] = check_venv()
    if not result["components"]["venv"]["exists"]:
        result["healthy"] = False

    # 6. Agent script checks
    agent_scripts = [
        "process_notice.py",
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
        path = AGENT_DIR / script
        agent_status[script] = check_file(path)
    result["components"]["agent_scripts"] = agent_status

    missing_agents = [k for k, v in agent_status.items() if not v.get("exists")]
    if missing_agents:
        result["healthy"] = False

    # 7. Log file checks
    log_files = ["work-notice-broker.log", "outreach.log", "agent-launcher.log"]
    log_status = {}
    for lf in log_files:
        path = LOG_DIR / lf
        log_status[lf] = check_file(path)
    result["components"]["log_files"] = log_status

    return result

# ── Reporting ────────────────────────────────────────────────────────────
def print_human_report(health: dict):
    """Print a human-readable status report."""
    print("\n" + "=" * 70)
    print("AI WORK AUTOMATION SYSTEM STATUS")
    print(f"Generated: {health['timestamp']}")
    print("=" * 70)

    # Overall status
    status_icon = "✓" if health["healthy"] else "⚠"
    status_text = "HEALTHY" if health["healthy"] else "DEGRADED"
    print(f"\nOverall: {status_icon} {status_text}")

    # Services
    print("\n── Services ──")
    for name, svc in health["components"].get("services", {}).items():
        icon = "✓" if svc["active"] else "○"
        print(f"  {icon} {name}: {svc['status']}")

    # Processes
    print("\n── Processes ──")
    for name, proc in health["components"].get("processes", {}).items():
        icon = "✓" if proc else "○"
        print(f"  {icon} {name}: {'running' if proc else 'not running'}")

    # Databases
    print("\n── Databases ──")
    for name, db in health["components"].items():
        if name.endswith("_db"):
            status = db.get("status", "unknown")
            icon = "✓" if status == "ok" else "⚠"
            counts = db.get("counts", {})
            counts_str = ", ".join(f"{k}: {v}" for k, v in counts.items())
            print(f"  {icon} {name}: {status} ({counts_str})")

    # Himalaya
    print("\n── Himalaya ──")
    hm = health["components"].get("himalaya", {})
    if hm.get("binary"):
        print(f"  ✓ Binary: available")
        if hm.get("accounts"):
            print(f"  ✓ Accounts: {', '.join(hm['accounts'])}")
        if hm.get("error"):
            print(f"  ⚠ Error: {hm['error']}")
    else:
        print(f"  ✗ Binary: NOT FOUND")

    # Venv
    print("\n── Virtual Environment ──")
    venv = health["components"].get("venv", {})
    if venv.get("exists"):
        print(f"  ✓ Python: {venv.get('python', 'ok')}")
    else:
        print(f"  ✗ Venv: NOT FOUND")

    # Agent scripts
    print("\n── Agent Scripts ──")
    for name, status in health["components"].get("agent_scripts", {}).items():
        if status.get("exists"):
            size = status.get("size", 0)
            print(f"  ✓ {name}: {size}B")
        else:
            print(f"  ✗ {name}: MISSING")

    # Recent activity
    print("\n── Recent Activity (24h) ──")
    notices_db = health["components"].get("work_notices_db", {})
    recent = notices_db.get("recent_notices_24h", 0)
    print(f"  Notices received: {recent}")

    # Log files
    print("\n── Log Files ──")
    for name, status in health["components"].get("log_files", {}).items():
        if status.get("exists"):
            size = status.get("size", 0)
            mtime = status.get("modified", "unknown")
            print(f"  ✓ {name}: {size}B, modified {mtime}")
        else:
            print(f"  ✗ {name}: NOT FOUND")

    print("\n" + "=" * 70)

def print_json_report(health: dict):
    """Print JSON report for machine consumption."""
    print(json.dumps(health, indent=2))

# ── CLI entry point ──────────────────────────────────────────────────────
def main():
    import argparse

    parser = argparse.ArgumentParser(description="System Status - AI Work Automation Health Check")
    parser.add_argument("--json", action="store_true", help="Output JSON instead of human-readable")
    parser.add_argument("--health", action="store_true", help="Health check mode (exit 0=ok, 1=degraded)")
    parser.add_argument("--verbose", action="store_true", help="Show all details")
    args = parser.parse_args()

    # Run health check
    health = health_check()

    if args.json:
        print_json_report(health)
    elif args.health:
        print_human_report(health)
        sys.exit(0 if health["healthy"] else 1)
    else:
        print_human_report(health)

        # Additional verbose details
        if args.verbose:
            print("\n── Detailed Checks ──")
            for component, data in health["components"].items():
                print(f"\n{component}:")
                if isinstance(data, dict):
                    for k, v in data.items():
                        print(f"  {k}: {v}")
                else:
                    print(f"  {data}")

        # Exit with appropriate code
        sys.exit(0 if health["healthy"] else 1)

if __name__ == "__main__":
    main()
