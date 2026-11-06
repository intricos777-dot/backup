<!-- Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work -->
# Service Automation Status

## space-edge-network — RESOLVED 2026-08-17
- Router imports fixed: `..drone.*` / `..satellite.*` → root-package imports (`drone.*`, `satellite.*`) with sys.path bootstrap in `backend/app/main.py` and `backend/app/fastapi_app.py`
- `neuromorphic.py` import fixed: `.services` → `..services`
- Full app wired: `uvicorn backend.app.main:app` serves all routers (health, drones, drone-health, drone-missions, satellites, satellite-health, grid, missions, neuromorphic, ground)
- systemd user unit `space-edge-network.service` now runs the full app on :5340
- `standalone_health.py` reduced to a re-export of the main app (kept for backwards compat)
- Tests: 17/17 pass (`python3 -m unittest discover -s tests`)

## quantum-loop
- Backend app added; runs with `uvicorn backend.app.main:app` on port 5360
