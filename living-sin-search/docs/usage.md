<!-- Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work -->
# Usage

CLI:
  python3 cli/lss.py "your question" /home/livings/Projects

Daemon:
  systemctl --user enable --now ~/Projects/living-sin-search/deploy/lss.service

Models:
  LSS_MODEL=llama3 python3 cli/lss.py "question"
  LSS_MODEL=mistral python3 cli/lss.py "question"

Web fallback:
  LSS_WEB_ENGINE=none cli/lss.py "question"
