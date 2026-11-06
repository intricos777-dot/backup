# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot)
.PHONY: install dev run clean

install:
	pip install -e .

dev:
	pip install -e ".[dev]"

run:
	polsia start

daemon:
	polsia start --daemon --interval 60

once:
	polsia start --once

init:
	polsia init

status:
	polsia status

log:
	polsia log

agents:
	polsia agents

clean:
	rm -rf *.egg-info __pycache__ .pytest_cache
	find . -type d -name __pycache__ -exec rm -rf {} + 2>/dev/null || true
