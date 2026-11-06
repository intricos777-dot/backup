#!/usr/bin/env python3
# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
"""
generate_lead_list.py — Scan LinkedIn/Indeed/Gmail for warm leads
and produce a prioritized outreach list.
"""
import json
import sqlite3
import subprocess
import os
from datetime import datetime

DB_PATH = "/home/livings/work-automation/db/outreach.db"
LOG_PATH = "/home/livings/work-automation/logs/lead-gen.log"

def log(msg, level="INFO"):
    ts = datetime.now().isoformat()
    print(f"[{ts}] [{level}] {msg}")
    with open(LOG_PATH, "a") as f:
        f.write(f"[{ts}] [{level}] {msg}\n")

def get_leads():
    """Pull all uncontacted jobs and unresponded Gmail inquiries."""
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()

    # Uncontacted jobs
    c.execute("""
        SELECT title, company, url, source FROM outreach_jobs
        WHERE status = 'pending' ORDER BY id DESC LIMIT 50
    """)
    jobs = c.fetchall()

    # Recent Gmail inquiries not yet responded to
    c.execute("""
        SELECT DISTINCT from_addr FROM outreach_emails
        WHERE replied = 0 AND sent_at > datetime('now', '-7 days')
    """)
    recent = c.fetchall()
    conn.close()

    return jobs, recent

def prioritize(jobs, recent):
    """Score and rank leads."""
    leads = []
    for title, company, url, source in jobs:
        score = 0
        title_l = title.lower()
        if any(w in title_l for w in ["ai", "llm", "agent", "automation", "python"]):
            score += 3
        if any(w in title_l for w in ["freelance", "contract", "remote", "part-time"]):
            score += 2
        if any(w in title_l for w in ["senior", "lead", "principal"]):
            score += 1
        leads.append({
            "type": "job",
            "title": title,
            "company": company,
            "url": url,
            "source": source,
            "score": score,
        })

    for (addr,) in recent:
        leads.append({
            "type": "email_inquiry",
            "contact": addr,
            "score": 5,  # Inbound > outbound
        })

    leads.sort(key=lambda x: -x["score"])
    return leads

def main():
    log("Generating lead list")
    jobs, recent = get_leads()
    leads = prioritize(jobs, recent)

    report = []
    report.append(f"AI Lead List — {datetime.now().isoformat()}")
    report.append(f"Total leads: {len(leads)} (jobs: {len(jobs)}, inquiries: {len(recent)})")
    report.append("")

    for i, lead in enumerate(leads[:20]):
        if lead["type"] == "job":
            report.append(f"{i+1}. [{lead['source'].upper()}] {lead['title']} @ {lead['company']} (score:{lead['score']})")
            report.append(f"   URL: {lead['url']}")
        else:
            report.append(f"{i+1}. [INBOUND] {lead['contact']} (score:{lead['score']})")
        report.append("")

    report_text = "\n".join(report)
    print(report_text)

    # Save to file
    out_path = "/home/livings/work-automation/logs/latest_leads.txt"
    with open(out_path, "w") as f:
        f.write(report_text)

    # Also send to email
    try:
        subprocess.run(
            ["himalaya", "message", "send"],
            input=f"From: intricos777@gmail.com\nTo: intricos777@gmail.com\nSubject: AI Lead List {datetime.now().date()}\n\n{report_text}",
            capture_output=True, text=True, timeout=30
        )
        log("Lead list emailed to self")
    except Exception as e:
        log(f"Failed to email lead list: {e}", "ERROR")

if __name__ == "__main__":
    main()
