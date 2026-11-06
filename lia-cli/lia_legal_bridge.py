#!/usr/bin/env python3
# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
"""
Lia Legal Bridge - Connects Lia memory system with Law Library
Provides email scanning via himalaya and legal case compilation

Features: config validation, error handling, graceful shutdown,
          health checks, improved client-facing output.

Usage:
  python3 lia_legal_bridge.py --query "employment discrimination"
  python3 lia_legal_bridge.py --health
"""

import asyncio
import json
import subprocess
import re
import sys
import signal
import logging
from datetime import datetime
from pathlib import Path
from typing import Dict, Any, List, Optional

# ── Configuration ──────────────────────────────────────────────────────
LEGAL_TOPICS = {
    "constitutional": ["1st amendment", "4th amendment", "14th amendment", "due process",
                       "equal protection", "free speech", "search and seizure", "civil rights"],
    "criminal": ["arrest", "conviction", "sentencing", "bail", "probation", "parole",
                 "criminal defense", "miranda", "plea"],
    "civil": ["lawsuit", "plaintiff", "defendant", "damages", "injunction", "settlement",
              "negligence", "tort", "contract dispute"],
    "family": ["divorce", "custody", "child support", "alimony", "adoption", "domestic",
               "restraining order", "marriage"],
    "employment": ["discrimination", "harassment", "wrongful termination", "wage theft",
                   "workers comp", "osha", "labor board"],
    "property": ["eviction", "landlord", "tenant", "foreclosure", "easement", "zoning",
                 "real estate", "property damage"],
    "business": ["llc", "corporation", "contract", "intellectual property", "patent",
                 "trademark", "securities", "fraud"],
    "immigration": ["visa", "green card", "deportation", "asylum", "uscis",
                    "immigration court", "naturalization"]
}

# ── Paths ───────────────────────────────────────────────────────────────
LIA_CLI_DIR = Path(__file__).parent
MEMORY_FILE = Path.home() / ".lia-cli" / "data" / "memory" / "lia-memory.vault.json"
LOG_DIR = LIA_CLI_DIR / "logs"
LOG_FILE = LOG_DIR / "lia-legal-bridge.log"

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
log = logging.getLogger("lia-legal-bridge")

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

    # Memory file check
    result["checks"]["memory_file"] = {
        "exists": MEMORY_FILE.exists(),
        "path": str(MEMORY_FILE),
    }
    if not MEMORY_FILE.exists():
        result["checks"]["memory_note"] = "Memory vault not found — legal memory search will be empty"
        # Not a fatal error, just a warning

    # Himalaya binary check
    try:
        r = subprocess.run(["which", "himalaya"], capture_output=True, text=True, timeout=5)
        result["checks"]["himalaya_binary"] = r.returncode == 0
        if not result["checks"]["himalaya_binary"]:
            result["healthy"] = False
            result["checks"]["himalaya_error"] = "himalaya binary not found"
    except Exception as e:
        result["checks"]["himalaya_binary"] = False
        result["checks"]["himalaya_error"] = str(e)
        result["healthy"] = False

    # Law library imports check
    try:
        sys.path.insert(0, str(Path(__file__).parent.parent / "law-library"))
        from src.database import init_db
        from src.api_clients import search_case_law, search_us_code
        result["checks"]["law_library"] = {
            "available": True,
            "database_module": "ok",
            "api_clients_module": "ok",
        }
    except ImportError as e:
        result["checks"]["law_library"] = {
            "available": False,
            "error": f"Import error: {e}",
        }
        result["healthy"] = False
    except Exception as e:
        result["checks"]["law_library"] = {
            "available": False,
            "error": str(e),
        }
        result["healthy"] = False

    # Legal topics check
    result["checks"]["legal_topics"] = {
        "count": len(LEGAL_TOPICS),
        "topics": list(LEGAL_TOPICS.keys()),
    }

    return result

def validate_config() -> bool:
    """Validate configuration at startup."""
    log.info("Validating configuration...")
    errors = []

    if not LIA_CLI_DIR.exists():
        errors.append(f"LIA_CLI_DIR not found: {LIA_CLI_DIR}")

    if not LOG_DIR.exists():
        try:
            LOG_DIR.mkdir(parents=True, exist_ok=True)
            log.info("Created log directory: %s", LOG_DIR)
        except Exception as e:
            errors.append(f"Cannot create log directory: {e}")

    if errors:
        for e in errors:
            log.error("Config error: %s", e)
        return False

    log.info("Configuration validated OK")
    return True

# ── Main class ──────────────────────────────────────────────────────────
class LiaLegalBridge:
    """Bridge between Lia memory system and Law Library"""

    def __init__(self):
        self.memory_file = MEMORY_FILE
        self._init_law_library()

    def _init_law_library(self):
        """Initialize law library connection with error handling."""
        try:
            sys.path.insert(0, str(Path(__file__).parent.parent / "law-library"))
            from src.database import init_db
            init_db()
            log.info("Law library database initialized")
        except ImportError as e:
            log.error("Cannot import law library: %s", e)
            raise
        except Exception as e:
            log.error("Law library initialization error: %s", e)
            raise

    def scan_emails(self, max_emails: int = 50) -> List[Dict[str, Any]]:
        """Scan emails via himalaya for legal content"""
        log.info("Scanning emails via himalaya (max: %d)", max_emails)
        legal_emails = []

        try:
            # List envelopes
            result = subprocess.run(
                ["himalaya", "envelope", "list", "-w", str(max_emails)],
                capture_output=True, text=True, timeout=30
            )

            if result.returncode != 0:
                log.error("Himalaya error: %s", result.stderr[:200])
                return legal_emails

            # Parse email IDs
            email_ids = []
            for line in result.stdout.strip().split("\n"):
                if line.strip():
                    parts = line.split()
                    if parts:
                        email_ids.append(parts[0])

            # Read each email and check for legal content
            for eid in email_ids[:max_emails]:
                if shutdown_requested:
                    log.info("Shutdown requested, stopping email scan")
                    break

                try:
                    msg_result = subprocess.run(
                        ["himalaya", "message", "read", eid],
                        capture_output=True, text=True, timeout=10
                    )

                    if msg_result.returncode == 0:
                        content = msg_result.stdout.lower()
                        subject = ""

                        # Extract subject from headers
                        for line in msg_result.stdout.split("\n"):
                            if line.lower().startswith("subject:"):
                                subject = line[8:].strip()
                                break

                        # Check for legal keywords
                        for topic, keywords in LEGAL_TOPICS.items():
                            for kw in keywords:
                                if kw in content or kw in subject.lower():
                                    legal_emails.append({
                                        "id": eid,
                                        "topic": topic,
                                        "keyword": kw,
                                        "subject": subject,
                                        "snippet": msg_result.stdout[:300]
                                    })
                                    break
                except subprocess.TimeoutExpired:
                    log.warning("Email read timed out for ID: %s", eid)
                    continue
                except Exception as e:
                    log.warning("Error reading email %s: %s", eid, e)
                    continue

        except FileNotFoundError:
            log.error("himalaya binary not found")
        except Exception as e:
            log.error("Email scan error: %s", e)

        log.info("Found %d emails with legal content", len(legal_emails))
        return legal_emails

    def scan_memory(self) -> List[Dict[str, Any]]:
        """Scan Lia memory vault for legal entries"""
        log.info("Scanning Lia memory vault...")
        legal_memories = []

        if not self.memory_file.exists():
            log.warning("Memory vault not found: %s", self.memory_file)
            return legal_memories

        try:
            with open(self.memory_file) as f:
                vault = json.load(f)

            for entry in vault.get("entries", []):
                if shutdown_requested:
                    break

                content = entry.get("content", "").lower()
                tags = [t.lower() for t in entry.get("tags", [])]

                for topic, keywords in LEGAL_TOPICS.items():
                    for kw in keywords:
                        if kw in content or any(kw in t for t in tags):
                            legal_memories.append({
                                "id": entry.get("id"),
                                "content": entry.get("content"),
                                "topic": topic,
                                "keyword": kw,
                                "timestamp": entry.get("timestamp")
                            })
                            break
        except json.JSONDecodeError as e:
            log.error("Memory vault JSON parse error: %s", e)
        except Exception as e:
            log.error("Memory scan error: %s", e)

        log.info("Found %d memory entries with legal content", len(legal_memories))
        return legal_memories

    def search_cases(self, queries: List[str], limit_per_query: int = 5) -> List[Dict[str, Any]]:
        """Search law library for cases"""
        log.info("Searching law library for %d queries", len(queries))
        all_cases = []

        try:
            from src.database import search_case_law
            from src.api_clients import search_case_law as api_search_cases
        except ImportError as e:
            log.error("Cannot import search functions: %s", e)
            return all_cases

        for query in queries[:10]:
            if shutdown_requested:
                break

            try:
                # Local database
                local_cases = search_case_law(query)
                for case in local_cases[:limit_per_query]:
                    all_cases.append({
                        "source": "local_db",
                        "query": query,
                        "case": case
                    })

                # CourtListener API
                api_cases = api_search_cases(query)
                for case in api_cases[:limit_per_query]:
                    all_cases.append({
                        "source": "courtlistener",
                        "query": query,
                        "case": case
                    })
            except Exception as e:
                log.error("Search error for '%s': %s", query, e)

        log.info("Found %d total cases", len(all_cases))
        return all_cases

    def compile_report(self, emails: List[Dict], memories: List[Dict], cases: List[Dict]) -> Dict[str, Any]:
        """Compile all findings into structured report"""
        report = {
            "generated": datetime.now().isoformat(),
            "summary": {
                "emails_scanned": len(emails),
                "memories_found": len(memories),
                "cases_found": len(cases)
            },
            "by_topic": {}
        }

        # Initialize topics
        for topic in LEGAL_TOPICS:
            report["by_topic"][topic] = {
                "emails": [],
                "memories": [],
                "cases": []
            }

        # Organize by topic
        for email in emails:
            topic = email.get("topic", "unknown")
            if topic in report["by_topic"]:
                report["by_topic"][topic]["emails"].append(email)

        for mem in memories:
            topic = mem.get("topic", "unknown")
            if topic in report["by_topic"]:
                report["by_topic"][topic]["memories"].append(mem)

        for case in cases:
            query = case.get("query", "").lower()
            for topic, keywords in LEGAL_TOPICS.items():
                if any(kw in query for kw in keywords):
                    if topic in report["by_topic"]:
                        report["by_topic"][topic]["cases"].append(case)
                    break

        # Remove empty topics
        report["by_topic"] = {k: v for k, v in report["by_topic"].items()
                             if any([v["emails"], v["memories"], v["cases"]])}

        return report

    def search_and_compile(self, query: str) -> Dict[str, Any]:
        """Main entry point: search emails, memory, and law library for a query"""
        print(f"\n{'='*60}")
        print(f"LEGAL RESEARCH: {query}")
        print(f"{'='*60}\n")

        # Determine relevant topics
        relevant_topics = []
        query_lower = query.lower()
        for topic, keywords in LEGAL_TOPICS.items():
            if any(kw in query_lower for kw in keywords) or topic in query_lower:
                relevant_topics.append(topic)

        if not relevant_topics:
            relevant_topics = ["civil", "constitutional"]  # Default topics

        log.info("Relevant topics: %s", relevant_topics)

        # Scan sources
        emails = self.scan_emails(max_emails=30)
        memories = self.scan_memory()

        # Filter by relevant topics
        emails = [e for e in emails if e.get("topic") in relevant_topics]
        memories = [m for m in memories if m.get("topic") in relevant_topics]

        # Build search queries
        queries = [query]
        for topic in relevant_topics:
            queries.extend(LEGAL_TOPICS[topic][:2])

        # Search law library
        cases = self.search_cases(list(set(queries)))

        # Compile report
        report = self.compile_report(emails, memories, cases)

        return report

    def display_report(self, report: Dict[str, Any]):
        """Display report to console with improved formatting"""
        print("\n" + "=" * 70)
        print("LEGAL CASE RESEARCH REPORT")
        print("=" * 70)
        print(f"Generated: {report['generated']}")
        print(f"Emails with legal content: {report['summary']['emails_scanned']}")
        print(f"Memory entries: {report['summary']['memories_found']}")
        print(f"Cases found: {report['summary']['cases_found']}")
        print("=" * 70)

        for topic, data in report["by_topic"].items():
            print(f"\n{'─'*50}")
            print(f"📌 {topic.upper()}")
            print(f"{'─'*50}")

            if data["emails"]:
                print(f"\n  📧 Emails ({len(data['emails'])}):")
                for e in data["emails"][:3]:
                    subject = e.get('subject', 'No subject')[:60]
                    keyword = e.get('keyword', 'unknown')
                    print(f"     • [{keyword}] {subject}")

            if data["memories"]:
                print(f"\n  🧠 Memories ({len(data['memories'])}):")
                for m in data["memories"][:3]:
                    content = m.get('content', '')[:60]
                    keyword = m.get('keyword', 'unknown')
                    print(f"     • [{keyword}] {content}...")

            if data["cases"]:
                print(f"\n  ⚖️  Cases ({len(data['cases'])}):")
                for c in data["cases"][:5]:
                    case_data = c.get("case", {})
                    name = case_data.get("caseName", case_data.get("name", "Unknown"))
                    cite = case_data.get("citation", case_data.get("cite", "N/A"))
                    print(f"     • {name} ({cite})")

        print("\n" + "=" * 70)

        # Print summary with counts
        print("\n📊 SUMMARY")
        print("-" * 40)
        total_emails = sum(len(d["emails"]) for d in report["by_topic"].values())
        total_memories = sum(len(d["memories"]) for d in report["by_topic"].values())
        total_cases = sum(len(d["cases"]) for d in report["by_topic"].values())
        print(f"  Total emails flagged: {total_emails}")
        print(f"  Total memories flagged: {total_memories}")
        print(f"  Total cases found: {total_cases}")
        print(f"  Topics covered: {len(report['by_topic'])}")

    def save_report(self, report: Dict[str, Any], output_dir: str = None) -> Path:
        """Save report to JSON file"""
        if output_dir is None:
            output_dir = LIA_CLI_DIR / "data"
        else:
            output_dir = Path(output_dir)

        output_dir.mkdir(exist_ok=True)
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filepath = output_dir / f"legal_report_{timestamp}.json"

        try:
            with open(filepath, "w") as f:
                json.dump(report, f, indent=2, default=str)
            log.info("Report saved to: %s", filepath)
            print(f"\n[*] Report saved to: {filepath}")
            return filepath
        except Exception as e:
            log.error("Failed to save report: %s", e)
            raise

# ── Async main with improved error handling ────────────────────────────
async def main():
    """Main entry point with CLI argument handling"""
    import argparse

    parser = argparse.ArgumentParser(description="Lia Legal Bridge - Legal Research Automation")
    parser.add_argument("--query", "-q", type=str, help="Legal research query")
    parser.add_argument("--health", action="store_true", help="Run health check and exit")
    parser.add_argument("--emails", action="store_true", help="Scan emails only")
    parser.add_argument("--memories", action="store_true", help="Scan memories only")
    parser.add_argument("--output", "-o", type=str, help="Output directory for report")
    args = parser.parse_args()

    # Health check mode
    if args.health:
        health = health_check()
        print(json.dumps(health, indent=2))
        sys.exit(0 if health["healthy"] else 1)

    # Validate config
    if not validate_config():
        log.error("Configuration validation failed")
        sys.exit(1)

    # Run health check and warn if degraded
    health = health_check()
    if not health["healthy"]:
        log.warning("Health check: DEGRADED")
        for check, status in health["checks"].items():
            if isinstance(status, dict) and status.get("available") is False:
                log.warning("  %s: %s", check, status.get("error"))

    bridge = LiaLegalBridge()

    # Email-only mode
    if args.emails:
        print("\n📧 SCANNING EMAILS FOR LEGAL CONTENT")
        print("-" * 40)
        emails = bridge.scan_emails(max_emails=50)
        print(f"\nFound {len(emails)} emails with legal content")
        for e in emails[:10]:
            print(f"  • [{e['topic']}] {e.get('subject', 'No subject')[:50]}")
        if len(emails) > 10:
            print(f"  ... and {len(emails) - 10} more")
        return

    # Memories-only mode
    if args.memories:
        print("\n🧠 SCANNING MEMORY FOR LEGAL CONTENT")
        print("-" * 40)
        memories = bridge.scan_memory()
        print(f"\nFound {len(memories)} memory entries with legal content")
        for m in memories[:10]:
            print(f"  • [{m['topic']}] {m.get('content', '')[:50]}...")
        if len(memories) > 10:
            print(f"  ... and {len(memories) - 10} more")
        return

    # Default: search with query
    if args.query:
        query = args.query
    else:
        # Default query for demonstration
        query = "employment discrimination"

    try:
        report = bridge.search_and_compile(query)
        bridge.display_report(report)

        if args.output:
            bridge.save_report(report, args.output)
        else:
            # Save to default location
            bridge.save_report(report)

    except ImportError as e:
        print(f"\n[!] Error: Law library not available - {e}")
        print("    Make sure law-library is installed and accessible")
        sys.exit(1)
    except Exception as e:
        print(f"\n[!] Error: {e}")
        log.exception("Unexpected error in main")
        sys.exit(1)

if __name__ == "__main__":
    asyncio.run(main())
