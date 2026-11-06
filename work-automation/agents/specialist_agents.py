#!/usr/bin/env python3
# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
"""
Starter agent templates for each classification.
Each agent receives a JSON payload on argv[1] and prints a JSON response.
These are PLACEHOLDERS — you customize each one for your actual capabilities.
"""
import json
import sys
from datetime import datetime

def handle(payload):
    classification = payload.get("classification", "general")
    subject = payload.get("subject", "")
    body = payload.get("body", "")
    sender = payload.get("sender", "")

    handlers = {
        "finance_agent": handle_finance,
        "tech_agent": handle_tech,
        "content_agent": handle_content,
        "sales_agent": handle_sales,
        "automation_agent": handle_automation,
        "research_agent": handle_research,
        "general_agent": handle_general,
    }

    handler_name = f"{classification}_agent" if classification in [
        "admin_finance", "tech_support", "content", "sales",
        "automation", "data_research"
    ] else "general_agent"

    # Map classification to handler
    map = {
        "admin_finance": "finance_agent",
        "tech_support": "tech_agent",
        "content": "content_agent",
        "sales": "sales_agent",
        "automation": "automation_agent",
        "data_research": "research_agent",
        "general": "general_agent",
    }
    handler_name = map.get(classification, "general_agent")
    handler = handlers.get(handler_name, handle_general)

    return handler(payload)


def handle_finance(payload):
    return json.dumps({
        "status": "ok",
        "response": f"""Thank you for your financial/administrative inquiry.

I've received your message regarding {payload.get('subject', 'your inquiry')} and will review it promptly.

For invoice or payment matters, please include your invoice number and any relevant details. For contract or proposal questions, let me know the specific area you'd like discuss.

I'll follow up within 2-4 hours with a detailed response.

— Intricos Automation""",
        "classification": "admin_finance"
    })


def handle_tech(payload):
    body = payload.get("body", "")
    subject = payload.get("subject", "")

    return json.dumps({
        "status": "ok",
        "response": f"""Thank you for reaching out about a technical issue.

I've logged your request: {subject}

To help me diagnose faster, please confirm:
- What exactly is happening (or not happening)
- Any error messages you see
- When the issue started
- What you were doing when it occurred

I'll investigate and get back to you with a solution or next steps within 1-3 hours.

— Intricos Automation""",
        "classification": "tech_support"
    })


def handle_content(payload):
    return json.dumps({
        "status": "ok",
        "response": f"""Thank you for your content request.

I've received your request for {payload.get('subject', 'content work')} and will review the requirements.

To make sure I deliver what you need, could you clarify:
- Format and length
- Target audience
- Tone and style preferences
- Any examples or references
- Deadline

I'll get back to you with a plan or first draft within 2-4 hours.

— Intricos Automation""",
        "classification": "content"
    })


def handle_sales(payload):
    return json.dumps({
        "status": "ok",
        "response": f"""Thank you for your sales inquiry.

I've received your message about {payload.get('subject', 'this opportunity')} and am reviewing it.

To help me give you the most relevant response, could you share:
- What you're looking for specifically
- Your timeline
- Any budget range or constraints
- What you've already tried or considered

I'll follow up within a few hours with next steps.

— Intricos Automation""",
        "classification": "sales"
    })


def handle_automation(payload):
    return json.dumps({
        "status": "ok",
        "response": f"""Thank you for your automation/integration inquiry.

I've received your request about {payload.get('subject', 'automation work')} and will assess the scope.

To help me give you an accurate approach and timeline, please share:
- What manual process you want to automate
- What tools/systems are involved (apps, APIs, spreadsheets)
- How often this runs and how much volume
- What a successful outcome looks like

I'll respond with a concrete plan within 1-3 hours.

— Intricos Automation""",
        "classification": "automation"
    })


def handle_research(payload):
    return json.dumps({
        "status": "ok",
        "response": f"""Thank you for your research request.

I've received your request for {payload.get('subject', 'research/data work')} and will begin gathering information.

To make sure I deliver exactly what you need, please clarify:
- What specific question or topic
- What format you need the results in
- Any sources you want me to use (or avoid)
- Deadline

I'll return findings within 2-4 hours.

— Intricos Automation""",
        "classification": "data_research"
    })


def handle_general(payload):
    return json.dumps({
        "status": "ok",
        "response": f"""Thank you for your message.

I've received your inquiry and am reviewing it now. I'll follow up with a substantive response within 2-4 hours.

If this is urgent, please reply with "URGENT" in the subject line and I'll prioritize it.

— Intricos Automation""",
        "classification": "general"
    })


if __name__ == "__main__":
    payload = json.loads(sys.argv[1]) if len(sys.argv) > 1 else json.loads(sys.stdin.read())
    print(handle(payload))
