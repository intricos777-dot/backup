<!-- Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work -->
# Kali Zen Suite — Virtualized Exploit Testbed

Builds a Kali-based target container + runner that:
- hosts an intentionally vulnerable app
- runs sqlmap, nuclei, nikto, nmap, ffuf, curl-based checks
- writes findings to `report.txt`
- intended to validate toolset + identify wrapper/patch needs

Usage:
  cd ~/Projects/kali-zen-suite/testbed
  docker compose up --build -d kali-target
  docker exec -it kali-target bash /workspace/test-runner.sh
  cat report.txt
