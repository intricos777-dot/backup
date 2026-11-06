# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot)
# Polsia — AI Business Builder (CLI for Linux)
#
# Polsia is an autonomous AI that builds and runs businesses online.
# It runs as a CLI tool on Linux with 9 specialized agents coordinated by an orchestrator.

## Commands

- `polsia init` — Configure business profile
- `polsia start` — Run all agents once
- `polsia start --daemon` — Run continuously
- `polsia start --agent <name>` — Run one agent
- `polsia status` — Show agent status
- `polsia agents` — List agents
- `polsia run <agent>` — Run a specific agent
- `polsia ask <question>` — Ask Polsia about your business
- `polsia log` — Show recent activity
- `polsia config` — Show config
- `polsia set <key> <value>` — Set config value
- `polsia dashboard` — Live dashboard

## Agents

- orchestrator — Coordinates all agents, CEO role
- social_media — Content creation and audience growth
- competitor_research — Market and competitor monitoring
- email_outreach — Email campaigns and cold outreach
- ads_management — Ad campaign management
- customer_support — Customer inquiry handling
- code_generation — Code writing and technical work
- business_planning — Strategy and roadmap
- finance — Revenue, expenses, and financial health

## Architecture

- `polsia/` — Main package
  - `cli.py` — CLI entry point (Click + Rich)
  - `config.py` — YAML configuration management
  - `agents/` — 9 agent implementations
  - `core/` — LLM interface, memory, tools
  - `utils/` — Helpers
- `~/.config/polsia/config.yaml` — Config file
- `~/.local/share/polsia/memory.json` — Agent memory

## LLM Support

Default: Claude Code CLI (`claude` binary).
Set `CLAUDE_CLI_PATH` for custom path.
Set `POLSIA_MOCK=true` for mock responses (testing).
