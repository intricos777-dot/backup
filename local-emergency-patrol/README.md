<!-- Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work -->
# Local Emergency Patrol

Distributed emergency response network. Paid local patrols so responders are already on-hand when every minute counts.

## Concept
- Verified emergency responders pick up paid patrol shifts in their local towns.
- While on patrol, they're within response radius of live incidents.
- Dispatch routes the nearest available responder instead of waiting for cross-town units.
- Responders earn per-shift + per-incident bonuses.

## Architecture
- `backend/` — FastAPI service: responder profiles, patrol scheduling, incident dispatch, payments
- `mobile/`  — responder + dispatch client apps
- `docs/`    — API spec, deployment runbooks
- `deploy/`  — docker compose, CI

## Status
Scaffold. Private repo.
