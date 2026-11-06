<!-- Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work -->
# Local Emergency Patrol

Distributed emergency response network. Verified local patrols so responders are already on-hand when every minute counts.

## Concept
- Verified emergency responders pick up paid patrol shifts in their local towns.
- While on patrol, they're within response radius of live incidents.
- Dispatch routes the nearest available responder instead of waiting for cross-town units.
- Responders earn per-shift + per-incident bonuses.
- Funding comes from responder time charges plus government subsidies.

## Architecture
- `backend/` — FastAPI service: responder profiles, patrol scheduling, incident dispatch, payroll, subsidies
- `mobile/`  — responder + dispatch client apps
- `docs/`    — API spec, subsidy playbook, compliance
- `deploy/`  — docker compose, CI
- `scripts/` — ops, payroll, subsidy reconciliation

## Status
Private. Scaffold.
