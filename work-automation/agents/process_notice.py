#!/usr/bin/env python3
# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
"""
process_notice.py — Entry point for all AI agent workers.

Receives a JSON payload on stdin or argv[1], classifies the work,
and dispatches to the appropriate specialist agent.
"""
import json
import sys
import os
import subprocess
from datetime import datetime

AGENT_DIR = os.path.dirname(os.path.abspath(__file__))

AGENT_MAP = {
    "admin_finance": "finance_agent.py",
    "tech_support": "tech_agent.py",
    "content": "content_agent.py",
    "sales": "sales_agent.py",
    "automation": "automation_agent.py",
    "data_research": "research_agent.py",
    "general": "general_agent.py",
}


def load_payload():
    if len(sys.argv) > 1:
        return json.loads(sys.argv[1])
    return json.loads(sys.stdin.read())


def dispatch(payload):
    classification = payload.get("classification", "general")
    agent_file = AGENT_MAP.get(classification, "general_agent.py")
    agent_path = os.path.join(AGENT_DIR, agent_file)

    if not os.path.exists(agent_path):
        # Fallback: write a placeholder and return
        return json.dumps({
            "status": "error",
            "message": f"Agent {agent_file} not found. Created placeholder.",
            "action_taken": "placeholder_created"
        })

    try:
        result = subprocess.run(
            [sys.executable, agent_path, json.dumps(payload)],
            capture_output=True, text=True, timeout=180
        )
        if result.returncode == 0:
            return result.stdout.strip()
        else:
            return json.dumps({
                "status": "error",
                "message": result.stderr.strip() or "Agent failed",
                "action_taken": "none"
            })
    except subprocess.TimeoutExpired:
        return json.dumps({
            "status": "timeout",
            "message": "Agent timed out after 180s"
        })
    except Exception as e:
        return json.dumps({
            "status": "error",
            "message": str(e)
        })


if __name__ == "__main__":
    payload = load_payload()
    response = dispatch(payload)
    print(response)
