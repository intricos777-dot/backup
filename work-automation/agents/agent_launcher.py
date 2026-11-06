#!/usr/bin/env python3
# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
"""
agent_launcher.py — Master controller for AI agent pool.

Monitors the work queue (sqlite), launches agent workers for pending
notices, tracks agent status, and reports results.
"""
import os
import sys
import json
import sqlite3
import subprocess
import threading
import time
from datetime import datetime

DB_PATH = "/home/livings/Projects/work-automation/db/work_notices.db"
LOG_PATH = "/home/livings/Projects/work-automation/logs/agent-launcher.log"
AGENT_DIR = "/home/livings/Projects/work-automation/agents"
VENV_PYTHON = "/home/livings/Projects/work-automation/venv/bin/python"
MAX_CONCURRENT = 4

def log(msg, level="INFO"):
    ts = datetime.now().isoformat()
    line = f"[{ts}] [{level}] {msg}"
    print(line)
    with open(LOG_PATH, "a") as f:
        f.write(line + "\n")

def get_pending_notices(limit=10):
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("""
        SELECT id, msg_id, subject, sender, body, classification
        FROM notices WHERE status = 'pending' OR status = 'processing'
        ORDER BY received_at ASC LIMIT ?
    """, (limit,))
    rows = c.fetchall()
    conn.close()
    return [{
        "id": r[0], "msg_id": r[1], "subject": r[2],
        "sender": r[3], "body": r[4], "classification": r[5]
    } for r in rows]

def mark_processing(notice_id):
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("UPDATE notices SET status = 'processing' WHERE id = ?", (notice_id,))
    conn.commit()
    conn.close()

def mark_done(notice_id, response, error=None):
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    if response:
        c.execute("""
            UPDATE notices SET status = 'responded', agent_response = ?,
            sent_at = CURRENT_TIMESTAMP WHERE id = ?
        """, (response, notice_id))
    else:
        c.execute("""
            UPDATE notices SET status = 'error', error = ? WHERE id = ?
        """, (error or "unknown", notice_id))
    conn.commit()
    conn.close()

def run_agent(notice):
    """Run the appropriate agent script for this notice."""
    classification = notice["classification"]
    agent_map = {
        "admin_finance": "finance_agent.py",
        "tech_support": "tech_agent.py",
        "content": "content_agent.py",
        "sales": "sales_agent.py",
        "automation": "automation_agent.py",
        "data_research": "research_agent.py",
        "general": "general_agent.py",
    }
    agent_file = agent_map.get(classification, "general_agent.py")
    agent_path = os.path.join(AGENT_DIR, agent_file)

    payload = json.dumps(notice)

    try:
        result = subprocess.run(
            [VENV_PYTHON, agent_path, payload],
            capture_output=True, text=True, timeout=180
        )
        if result.returncode == 0:
            try:
                resp = json.loads(result.stdout.strip())
                return resp.get("response", result.stdout.strip()), None
            except json.JSONDecodeError:
                return result.stdout.strip(), None
        else:
            return None, result.stderr.strip() or "Agent exited non-zero"
    except subprocess.TimeoutExpired:
        return None, "Agent timed out"
    except Exception as e:
        return None, str(e)

def worker_loop():
    """Continuously process pending notices."""
    log("Agent launcher worker started")
    while True:
        try:
            pending = get_pending_notices(limit=MAX_CONCURRENT)
            if not pending:
                log("No pending notices, sleeping 10s")
                time.sleep(10)
                continue

            for notice in pending:
                if notice["status"] == "processing":
                    continue
                mark_processing(notice["id"])
                response, error = run_agent(notice)
                mark_done(notice["id"], response, error)
                log(f"Notice {notice['id']} done: {'OK' if response else 'FAIL'}")

        except Exception as e:
            log(f"Worker loop exception: {e}", "ERROR")
            time.sleep(10)

if __name__ == "__main__":
    w = threading.Thread(target=worker_loop, daemon=True)
    w.start()
    # Keep main thread alive
    try:
        while True:
            time.sleep(60)
    except KeyboardInterrupt:
        log("Agent launcher shutting down")
