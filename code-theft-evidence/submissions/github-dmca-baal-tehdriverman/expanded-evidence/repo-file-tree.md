<!-- Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work -->
# Baal-TehDriverman Repo File Trees (Public API Snapshot)

Retrieved 2026-08-08 via GitHub Trees API.

## polsia-agents
```
__pycache__/polsia_logistics.cpython-314.pyc
__pycache__/polsia_production.cpython-314.pyc
__pycache__/run_agents.cpython-314.pyc
autonomous_orchestrator.py
business_automation/ACTION_PLAN.md
business_automation/ACTION_PLAN_v2.md
business_automation/Baal-TehDriverman/README.md
business_automation/Baal-TehDriverman/correspondence/SKILL.md
business_automation/Baal-TehDriverman/court-filings/2026_SOVEREIGN_DEFENSE.md
business_automation/Baal-TehDriverman/farm-and-land/HILL_HEMP_FARM_BUSINESS_PLAN.md
business_automation/Baal-TehDriverman/grants/FEDERAL_STATE_GRANTS_CATALOG.md
business_automation/Baal-TehDriverman/legal/war-chest/SKILL.md
```

## vm-ai-gateway
```
.github/workflows/ci.yml
.gitignore
README.md
benchmark.py
install-systemd-services.sh
lilith-gateway/Dockerfile
lilith-gateway/abyssal_nssp_edge.py
lilith-gateway/gateway-server.py
lilith-gateway/gateway_server.py
lilith-gateway/gateway_server_aiohttp.py
lilith-gateway/gateway_server_edge.py
lilith-gateway/inventory-refresh.sh
lilith-gateway/launch-gateway.sh
lilith-gateway/lilith-gateway.service
lilith-gateway/llm_providers.py
lilith-gateway/requirements.txt
lilith-gateway/scan_apps.py
lilith-gateway/scan_vms.py
lilith-gateway/static/index.html
lilith-gateway/static/lilith-icon.png
lilith-gateway/static/lilith-icon.svg
lilith-gateway/test_gateway.py
lilith-gateway/vm_helper.sh
opex/packet_sync.py
scripts/
```

## unified-dashboard
```
.env.example
Dev Console/.env.example
Dev Console/.gitignore
Dev Console/Cheat Engine/Extensions/AITools/{AI128x128.png, AIDialog.LFM, LICENSE, README.md, aibase.lua, loadorder.txt, tools/aitools.lua}
Dev Console/Cheat Engine/Extensions/UETools/{LICENSE, UEInfoScanner.LUA, UEInfoStructureDissect.LUA}
Dev Console/Cheat Engine/{LICENSE, Languages/language.ini, autorun/*.LUA}
```

## AbyssalAssetsstandalone
```
.env.example
.github/workflows/build-apk.yml
.github/workflows/convergence.yml
.opencode/opencode.json
.opencode/skills/{abyssal-architecture,antigravity-ingestion-bridge,business-analytics-swarm,client-codebase,cryptid-bestiary,external-worker-bridge,frontier-cognitive-maps,hermes-mcp-bridge,hermes-skill-marketplace,himalaya-email-swarm,kairos-dream-system,linux-conversion,living-sin-gm,lyra-integration,market-system,metaconscious-singularity-node,nvidia-gratitude-driver,ouroboros-agent-system,ouroboros-autonomous-rnn,scribe-ledger-system,sephirotic-court-waves,server-codebase,skill-system,speculative-cerebellum,swarm-orchestration,yeshua-causality-gate}/SKILL.md
agents/{agent_bridge.py, agent_himalaya.py, desktop_agents/nssp_token_bridge.py}
gta_mods/msn_gta_bridge.yaml
server/{lochness_bridge.py, msn_economy_bridge.py}
```

## Code Snippets Retrieved

### polsia-agents/autonomous_orchestrator.py (header)
```python
#!/usr/bin/env python3
"""
Polsia-Bidirectional Memory Integration — Complete Autonomous Business Orchestration.
Connects Polsia agents (Log-Orch, Prod-Orch, Biz-Orch) with the bidirectional recurrent memory engine
and all Eric's business systems: NGD Bridge, Lilith Gateway, Dispatch, Forex, Legal, Grants.
"""
import json, os, signal, sys, time, math, sqlite3
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional
from dataclasses import dataclass, field

DEFAULT_DEPTH = 3
MAX_DEPTH = 7
COHERENCE_DROP_THRESHOLD = 0.60
DRIFT_THRESHOLD = 0.75
```

### vm-ai-gateway/lilith-gateway/gateway-server.py (header)
```python
#!/home/tehlappy/🜏 Lilith/_shared/gateway/venv/bin/python3
"""
🜏 Lilith Gateway Server — FastAPI
GUI access to all apps, VMs, and system status
Serves: http://localhost:8080
"""
from fastapi import FastAPI, HTTPException, WebSocket, WebSocketDisconnect
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.static import StaticFiles
import uvicorn
```

### vm-ai-gateway/lilith-gateway/llm_providers.py (header)
```python
"""
🜏 Lilith LLM Provider Router — Unified multi-LLM abstraction layer.
Routes requests to any provider: NVIDIA NIM, OpenAI, Anthropic, Google Gemini,
Groq, OpenRouter, Together AI, and local Ollama.
"""
LILITH_DIR = Path.home() / ".lilith"
PROVIDER_CONFIG_PATH = LILITH_DIR / "providers.json"
```

- Baal-TehDriverman/hermes-agent-self-evolution-asshole — Hermes derivative variant
