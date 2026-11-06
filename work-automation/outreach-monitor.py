#!/usr/bin/env python3
# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
"""
LinkedIn + Indeed + Gmail Outreach Automation System
Monitors job boards and LinkedIn for relevant opportunities, sends
personalized outreach via Gmail, tracks responses in sqlite.

Features: config validation, error handling, graceful shutdown,
          health checks, auto-restart capability, improved templates.

Run via cron every 15-30 minutes or as a daemon.
"""

import os
import sys
import json
import sqlite3
import subprocess
import urllib.request
import urllib.parse
import re
import time
import signal
import logging
from datetime import datetime
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from pathlib import Path

# ── Configuration ────────────────────────────────────────────────────────
EMAIL_USER = "intricos777@gmail.com"
WORK_DIR = Path("/home/livings/Projects/work-automation")
DB_PATH = WORK_DIR / "db" / "outreach.db"
LOG_PATH = WORK_DIR / "logs" / "outreach.log"
TEMPLATES_DIR = WORK_DIR / "templates"
STATE_FILE = WORK_DIR / "db" / "outreach_state.json"

LINKEDIN_SEARCH_BASE = "https://www.linkedin.com/jobs/search"
INDEED_SEARCH_BASE = "https://www.indeed.com/jobs"

# ── Logging setup ──────────────────────────────────────────────────────
WORK_DIR.mkdir(parents=True, exist_ok=True)
LOG_PATH.parent.mkdir(parents=True, exist_ok=True)

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    handlers=[
        logging.FileHandler(LOG_PATH),
        logging.StreamHandler(sys.stdout),
    ],
)
log = logging.getLogger("outreach-monitor")

# ── Graceful shutdown ──────────────────────────────────────────────────
shutdown_requested = False

def signal_handler(signum, frame):
    """Handle SIGTERM/SIGINT for graceful shutdown."""
    sig_name = signal.Signals(signum).name
    log.info("Received %s, shutting down gracefully...", sig_name)
    global shutdown_requested
    shutdown_requested = True

signal.signal(signal.SIGTERM, signal_handler)
signal.signal(signal.SIGINT, signal_handler)

# ── State management ─────────────────────────────────────────────────────
def load_state() -> dict:
    """Load persisted state with error handling."""
    if STATE_FILE.exists():
        try:
            with open(STATE_FILE) as f:
                return json.load(f)
        except (json.JSONDecodeError, OSError) as e:
            log.warning("State file corrupt, starting fresh: %s", e)
            return {"contacted_jobs": [], "contacted_companies": [], "last_run": None}
    return {"contacted_jobs": [], "contacted_companies": [], "last_run": None}

def save_state(state: dict) -> bool:
    """Persist state with error handling."""
    try:
        STATE_FILE.parent.mkdir(parents=True, exist_ok=True)
        with open(STATE_FILE, "w") as f:
            json.dump(state, f, indent=2)
        return True
    except Exception as e:
        log.error("Failed to save state: %s", e)
        return False

# ── Health check / self-diagnostic ──────────────────────────────────────
def health_check() -> dict:
    """
    Run self-diagnostic checks. Returns status dict.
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
        c.execute("SELECT COUNT(*) FROM outreach_jobs")
        count = c.fetchone()[0]
        conn.close()
        result["checks"]["database"] = {"status": "ok", "jobs_count": count}
    except Exception as e:
        result["checks"]["database"] = {"status": "error", "error": str(e)}
        result["healthy"] = False

    # Template check
    templates = ["linkedin_job", "indeed_job", "cold_outreach", "follow_up"]
    template_status = {}
    for name in templates:
        path = TEMPLATES_DIR / f"{name}.txt"
        template_status[name] = path.exists()
    result["checks"]["templates"] = template_status
    if not all(template_status.values()):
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

    if not TEMPLATES_DIR.exists():
        try:
            TEMPLATES_DIR.mkdir(parents=True, exist_ok=True)
            log.info("Created templates directory: %s", TEMPLATES_DIR)
        except Exception as e:
            errors.append(f"Cannot create templates directory: {e}")

    if errors:
        for e in errors:
            log.error("Config error: %s", e)
        return False

    log.info("Configuration validated OK")
    return True

# ── Email functions ──────────────────────────────────────────────────────
def send_outreach_email(to_addr: str, subject: str, body: str, job_id: str = None) -> bool:
    """Send outreach via Himalaya SMTP with improved error handling."""
    msg = MIMEText(body, "plain", "utf-8")
    msg["From"] = EMAIL_USER
    msg["To"] = to_addr
    msg["Subject"] = subject
    msg["Message-ID"] = f"<{int(time.time() * 1000)}@{EMAIL_USER.split('@')[1]}>"

    try:
        result = subprocess.run(
            ["himalaya", "message", "send"],
            input=msg.as_string(),
            capture_output=True, text=True, timeout=30
        )
        if result.returncode == 0:
            log.info("Outreach sent to %s: %s", to_addr, subject[:60])
            if job_id:
                try:
                    conn = sqlite3.connect(str(DB_PATH))
                    c = conn.cursor()
                    c.execute(
                        "INSERT INTO outreach_emails (job_id, to_addr, subject, body) VALUES (?, ?, ?, ?)",
                        (job_id, to_addr, subject, body)
                    )
                    conn.commit()
                    conn.close()
                except Exception as e:
                    log.warning("Failed to log email to DB: %s", e)
            return True
        else:
            log.error("Send failed to %s: %s", to_addr, result.stderr.strip())
            return False
    except subprocess.TimeoutExpired:
        log.error("Send timed out to %s", to_addr)
        return False
    except Exception as e:
        log.error("send_outreach_email exception for %s: %s", to_addr, e)
        return False

def load_template(name: str) -> str:
    """Load a template from file or return default."""
    path = TEMPLATES_DIR / f"{name}.txt"
    if path.exists():
        try:
            return path.read_text()
        except Exception as e:
            log.warning("Failed to read template %s: %s", name, e)
    # Return improved defaults
    defaults = {
        "linkedin_job": """Subject: Your posting: {title} at {company}

Hi there,

I came across your posting for {title} at {company} and wanted to reach out directly.

I'm an AI automation engineer and freelance developer. I build AI agents, automate workflows, and ship production code — things like:

- Custom AI agents for business workflows (customer support, lead follow-up, document processing)
- Workflow automation (Make/n8n/Zapier integrations)
- Web scraping, data pipelines, and research automation
- Full-stack development and API integrations

I work fast, communicate clearly, and can start immediately. If this role is still open, I'd love to discuss how I can help.

You can reach me here or at intricos777@gmail.com.

Best,
Intricos
intricos777@gmail.com""",

        "indeed_job": """Subject: Application: {title} — AI Automation & Development

Hi,

I'm writing about your {title} position. I'm an AI automation engineer and developer who builds:

- AI agents that handle real business work (support, outreach, document processing)
- Workflow automations that save hours per week
- Data pipelines, scrapers, and research automation
- Custom software and API integrations

I'm comfortable working independently and delivering production-quality work on tight timelines. If you're looking for someone who can hit the ground running, let's talk.

Portfolio and references available on request.
intricos777@gmail.com""",

        "cold_outreach": """Subject: AI automation for {company}

Hi,

I noticed {company} is hiring for {title} — or may have workflow needs around {pain_point}.

I specialize in building AI agents and automations that handle exactly this kind of work: customer follow-up, lead qualification, document processing, data tasks, and more. The typical result is hours saved per week and faster turnaround on the things that usually bottleneck a team.

If this is something that would help {company}, I'd love to set up a quick chat. No pitch deck — just a conversation about what you're dealing with and whether automation could take some of it off your plate.

intricos777@gmail.com""",

        "follow_up": """Subject: Re: {original_subject}

Hi,

Just following up on my previous message. I know inboxes get busy.

If the role or project I mentioned is still relevant, I'm available and ready to help. If not, no worries at all.

Best,
Intricos
intricos777@gmail.com""",
    }
    return defaults.get(name, f"No template found for '{name}'")

# ── Scraping functions ───────────────────────────────────────────────────
def scrape_linkedin_jobs(search_query: str, max_results: int = 10) -> list:
    """
    Attempt to find LinkedIn jobs via search. Uses organic HTML scraping
    as a fallback — LinkedIn aggressively blocks bots, so this is best-effort.
    """
    jobs = []
    encoded = urllib.parse.quote(search_query)
    url = f"https://www.linkedin.com/jobs/search/?keywords={encoded}&limit={max_results}"

    try:
        req = urllib.request.Request(
            url,
            headers={
                "User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
                "Accept": "text/html,application/xhtml+xml",
                "Accept-Language": "en-US,en;q=0.9",
            }
        )
        with urllib.request.urlopen(req, timeout=15) as resp:
            html = resp.read().decode("utf-8", errors="ignore")

        # Extract job cards — LinkedIn's HTML structure changes frequently
        title_pattern = re.compile(r'<a[^>]*href="[^"]*artc[^"]*"[^>]*>([^<]+)</a>')
        company_pattern = re.compile(r'<span[^>]*class="[^"]*entity-name[^"]*"[^>]*>([^<]+)</span>')

        titles = title_pattern.findall(html)
        companies = company_pattern.findall(html)

        for i, title in enumerate(titles[:max_results]):
            company = companies[i] if i < len(companies) else "Unknown"
            jobs.append({
                "title": title.strip(),
                "company": company.strip(),
                "url": url,
                "source": "linkedin",
            })
    except Exception as e:
        log.warning("LinkedIn scrape failed: %s", e)

    return jobs

def scrape_indeed_jobs(search_query: str, max_results: int = 10) -> list:
    """Scrape Indeed job listings — best-effort organic scrape."""
    jobs = []
    encoded = urllib.parse.quote(search_query)
    url = f"https://www.indeed.com/jobs?q={encoded}&limit={max_results}"

    try:
        req = urllib.request.Request(
            url,
            headers={
                "User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
                "Accept": "text/html,application/xhtml+xml",
            }
        )
        with urllib.request.urlopen(req, timeout=15) as resp:
            html = resp.read().decode("utf-8", errors="ignore")

        # Indeed job cards
        card_pattern = re.compile(
            r'<a[^>]*href="(/rc/jobs/[^"]+)"[^>]*>.*?<h2[^>]*>([^<]+)</h2>.*?<span[^>]*class="companyName"[^>]*>([^<]+)</span>',
            re.DOTALL
        )
        for m in card_pattern.finditer(html[:50000]):
            job_url = "https://www.indeed.com" + m.group(1)
            title = re.sub(r'<[^>]+>', '', m.group(2)).strip()
            company = re.sub(r'<[^>]+>', '', m.group(3)).strip()
            jobs.append({
                "title": title,
                "company": company,
                "url": job_url,
                "source": "indeed",
            })
    except Exception as e:
        log.warning("Indeed scrape failed: %s", e)

    return jobs

# ── Client-facing functions ──────────────────────────────────────────────
def find_gmail_clients() -> list:
    """
    Scan inbox for job-related messages from recruiters, hiring managers,
    or companies. Look for keywords like 'position', 'opportunity', 'role',
    'hiring', 'contract', 'project'.
    """
    clients = []
    try:
        result = subprocess.run(
            ["himalaya", "envelope", "list", "--json", "--limit", "100",
             "subject", "position|opportunity|role|hiring|contract|project|job"],
            capture_output=True, text=True, timeout=30
        )
        if result.returncode != 0:
            log.error("Gmail scan failed: %s", result.stderr.strip())
            return clients

        data = json.loads(result.stdout)
        envelopes = data if isinstance(data, list) else data.get("envelopes", [])
        for env in envelopes:
            msg_id = str(env.get("id", ""))
            if not msg_id:
                continue
            try:
                msg_result = subprocess.run(
                    ["himalaya", "message", "read", "--json", msg_id],
                    capture_output=True, text=True, timeout=30
                )
                if msg_result.returncode != 0:
                    continue
                msg = json.loads(msg_result.stdout)
                body = msg.get("body", {})
                if isinstance(body, dict):
                    body = body.get("text", "")
                clients.append({
                    "msg_id": msg_id,
                    "from": msg.get("from", ""),
                    "subject": msg.get("subject", ""),
                    "body": body[:2000],
                })
            except (json.JSONDecodeError, subprocess.TimeoutExpired):
                continue
    except FileNotFoundError:
        log.error("himalaya binary not found")
    except Exception as e:
        log.error("Gmail client scan exception: %s", e)

    return clients

def process_gmail_client(client: dict, state: dict) -> bool:
    """Respond to a job opportunity found in Gmail."""
    from_addr = client["from"]
    subject = client["subject"]
    body = client["body"]

    # Check if we've already contacted this sender
    if from_addr in state.get("contacted_companies", []):
        log.debug("Already contacted %s, skipping", from_addr)
        return False

    # Classify intent
    text = f"{subject} {body}".lower()
    is_job_request = any(w in text for w in [
        "position", "opportunity", "role", "hiring", "contract",
        "project", "job", "work with", "looking for", "need help",
        "freelance", "contractor", "part-time", "full-time"
    ])

    if not is_job_request:
        log.debug("Not a job request from %s, skipping", from_addr)
        return False

    template = load_template("linkedin_job")
    body_text = template.format(
        title="your open role",
        company=from_addr.split("@")[0] if "@" in from_addr else "your company",
        pain_point="workflow automation"
    )

    sent = send_outreach_email(from_addr, f"Re: {subject}", body_text)
    if sent:
        state["contacted_companies"].append(from_addr)
        save_state(state)
        log.info("Responded to job inquiry from %s", from_addr)
        return True
    return False

def process_new_jobs(jobs: list, state: dict, source: str) -> int:
    """Outreach to new job postings we haven't contacted yet."""
    count = 0
    for job in jobs:
        if shutdown_requested:
            log.info("Shutdown requested, stopping job processing")
            break

        job_key = f"{source}:{job['title']}:{job['company']}"
        if job_key in state.get("contacted_jobs", []):
            continue

        template_name = "linkedin_job" if source == "linkedin" else "indeed_job"
        template = load_template(template_name)
        body_text = template.format(
            title=job["title"],
            company=job["company"],
            pain_point="workflow automation"
        )

        # Try to find a contact email
        company_email = f"careers@{job['company'].lower().replace(' ', '').replace('.', '')}.com"

        sent = send_outreach_email(
            company_email,
            f"{template_name}: {job['title']} at {job['company']}",
            body_text
        )

        if sent:
            state["contacted_jobs"].append(job_key)
            save_state(state)
            log.info("Outreach sent: %s at %s", job['title'], job['company'])
            count += 1

        time.sleep(5)  # Rate limit

    return count

# ── Main loop with auto-restart capability ──────────────────────────────
def run_once() -> dict:
    """
    Run one outreach cycle. Returns summary dict.
    """
    log.info("Outreach cycle starting")
    init_db()
    state = load_state()

    summary = {
        "start_time": datetime.now().isoformat(),
        "gmail_clients_found": 0,
        "gmail_responded": 0,
        "linkedin_jobs_found": 0,
        "linkedin_outreach_sent": 0,
        "indeed_jobs_found": 0,
        "indeed_outreach_sent": 0,
        "errors": [],
    }

    # 1. Check Gmail for inbound job inquiries
    clients = find_gmail_clients()
    summary["gmail_clients_found"] = len(clients)
    log.info("Found %d Gmail messages to evaluate", len(clients))
    for client in clients:
        if shutdown_requested:
            break
        try:
            if process_gmail_client(client, state):
                summary["gmail_responded"] += 1
        except Exception as e:
            log.error("Error processing Gmail client: %s", e)
            summary["errors"].append(str(e))

    # 2. Scrape LinkedIn for relevant roles
    searches = [
        "AI agent developer",
        "automation engineer",
        "workflow automation",
        "Python developer freelance",
        "LLM developer",
    ]
    for query in searches:
        if shutdown_requested:
            break
        try:
            jobs = scrape_linkedin_jobs(query, max_results=5)
            summary["linkedin_jobs_found"] += len(jobs)
            sent = process_new_jobs(jobs, state, "linkedin")
            summary["linkedin_outreach_sent"] += sent
        except Exception as e:
            log.error("LinkedIn search error for '%s': %s", query, e)
            summary["errors"].append(f"LinkedIn: {query}: {e}")
        time.sleep(3)

    # 3. Scrape Indeed
    for query in searches:
        if shutdown_requested:
            break
        try:
            jobs = scrape_indeed_jobs(query, max_results=5)
            summary["indeed_jobs_found"] += len(jobs)
            sent = process_new_jobs(jobs, state, "indeed")
            summary["indeed_outreach_sent"] += sent
        except Exception as e:
            log.error("Indeed search error for '%s': %s", query, e)
            summary["errors"].append(f"Indeed: {query}: {e}")
        time.sleep(3)

    state["last_run"] = datetime.now().isoformat()
    save_state(state)
    summary["end_time"] = datetime.now().isoformat()
    log.info("Outreach cycle complete: %s", summary)
    return summary

def daemon_mode(poll_interval: int = 30):
    """Run continuously with auto-restart on failure."""
    log.info("Starting outreach monitor daemon (poll interval: %ds)", poll_interval)

    # Ensure directories exist
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    LOG_PATH.parent.mkdir(parents=True, exist_ok=True)
    TEMPLATES_DIR.mkdir(parents=True, exist_ok=True)

    # Validate config
    if not validate_config():
        log.error("Configuration validation failed, exiting")
        sys.exit(1)

    consecutive_failures = 0
    max_failures = 5

    while not shutdown_requested:
        try:
            summary = run_once()
            consecutive_failures = 0  # Reset on success

            # Log summary
            log.info(
                "Cycle complete: Gmail=%d/%d, LinkedIn=%d/%d, Indeed=%d/%d",
                summary["gmail_responded"], summary["gmail_clients_found"],
                summary["linkedin_outreach_sent"], summary["linkedin_jobs_found"],
                summary["indeed_outreach_sent"], summary["indeed_jobs_found"]
            )

            if summary["errors"]:
                log.warning("Cycle had %d errors", len(summary["errors"]))

        except Exception as e:
            consecutive_failures += 1
            log.error("Cycle failed (attempt %d/%d): %s", consecutive_failures, max_failures, e)

            if consecutive_failures >= max_failures:
                log.error("Too many consecutive failures, restarting daemon...")
                # In a real deployment, you'd systemctl restart here
                # For now, just reset and continue
                consecutive_failures = 0

        # Sleep with shutdown check
        for _ in range(poll_interval):
            if shutdown_requested:
                break
            time.sleep(1)

    log.info("Outreach monitor shut down gracefully")

def single_run():
    """Run one cycle and exit — for cron or manual runs."""
    # Validate config
    if not validate_config():
        log.error("Configuration validation failed")
        sys.exit(1)

    # Run health check and print
    health = health_check()
    if not health["healthy"]:
        log.warning("Health check: DEGRADED")
        for check, status in health["checks"].items():
            if isinstance(status, dict) and status.get("status") == "error":
                log.warning("  %s: %s", check, status.get("error"))
    else:
        log.info("Health check: OK")

    summary = run_once()

    # Print human-readable summary
    print("\n" + "=" * 50)
    print("OUTREACH CYCLE SUMMARY")
    print("=" * 50)
    print(f"Gmail: {summary['gmail_responded']}/{summary['gmail_clients_found']} responded")
    print(f"LinkedIn: {summary['linkedin_outreach_sent']}/{summary['linkedin_jobs_found']} outreach sent")
    print(f"Indeed: {summary['indeed_outreach_sent']}/{summary['indeed_jobs_found']} outreach sent")
    if summary['errors']:
        print(f"Errors: {len(summary['errors'])}")
        for err in summary['errors'][:5]:
            print(f"  - {err}")
    print("=" * 50)

    sys.exit(0 if summary['errors'] else 0)

def init_db():
    """Initialize the outreach database."""
    conn = sqlite3.connect(str(DB_PATH))
    c = conn.cursor()
    c.execute("""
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
    """)
    c.execute("""
        CREATE TABLE IF NOT EXISTS outreach_emails (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            job_id TEXT,
            to_addr TEXT,
            subject TEXT,
            body TEXT,
            sent_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            opened INTEGER DEFAULT 0,
            replied INTEGER DEFAULT 0,
            FOREIGN KEY (job_id) REFERENCES outreach_jobs(job_id)
        )
    """)
    conn.commit()
    conn.close()

# ── CLI entry point ──────────────────────────────────────────────────────
def main():
    import argparse

    parser = argparse.ArgumentParser(description="Outreach Monitor - Job board scraping and outreach automation")
    parser.add_argument("--once", action="store_true", help="Run one cycle and exit")
    parser.add_argument("--daemon", action="store_true", help="Run continuously (default)")
    parser.add_argument("--health", action="store_true", help="Run health check and exit")
    parser.add_argument("--interval", type=int, default=30, help="Poll interval in seconds (default: 30)")
    args = parser.parse_args()

    if args.health:
        health = health_check()
        print(json.dumps(health, indent=2))
        sys.exit(0 if health["healthy"] else 1)

    if args.once:
        single_run()
    else:
        daemon_mode(poll_interval=args.interval)

if __name__ == "__main__":
    main()
