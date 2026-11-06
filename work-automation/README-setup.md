<!-- Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work -->
# AI Work Automation System — Setup Guide

## Step 1: Get Gmail App Passwords
Go to https://myaccount.google.com/apppasswords
Generate TWO 16-character app passwords:
- One named "intricos777-imap" (for reading inbox)
- One named "intricos777-smtp" (for sending replies)

## Step 2: Set Credentials
GMAIL_IMAP_PWD="your-16-char-imap-password" \
GMAIL_SMTP_PWD="your-16-char-smtp-password" \
python3 set-credentials-env.py

## Step 3: Test the Broker
source venv/bin/activate
timeout 20 python3 work-notice-broker.py
tail -20 logs/work-notice-broker.log

## Step 4: Start Services
sudo systemctl start work-notice-broker agent-launcher
sudo systemctl enable work-notice-broker agent-launcher

## Step 5: Verify
python3 system_status.py
tail -f logs/*.log

## Project Structure
work-automation/
├── work-notice-broker.py    # Main broker: reads email, dispatches to agents, sends replies
├── agents/
│   ├── process_notice.py    # Entry point that routes to specialist agents
│   ├── agent_launcher.py    # Background worker that processes queued notices
│   ├── general_agent.py     # Default agent (uses Ollama if available)
│   ├── specialist_agents.py # Finance, tech, content, sales, automation, research
│   └── *.py                 # Individual agent scripts
├── outreach-monitor.py       # LinkedIn + Indeed + Gmail job board scanner
├── generate_lead_list.py     # Lead prioritization report
├── system_status.py          # One-screen status dashboard
├── set-credentials-env.py    # Credential setup from env vars
├── pass_emulator.py          # GPG-free password store (Fernet encryption)
├── templates/               # Email templates for outreach
├── db/                      # SQLite databases
├── logs/                    # Log files
├── crontab.txt              # Cron schedule
└── *.service                # Systemd service files
