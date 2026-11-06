<!-- Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work -->
# LandBridge — Global Trucker Shipping & Receiving GPS

Phone GPS app for truckers: claim loads, run lanes, check in at receivers, and log trips — anywhere on land, in any region.

- **Global by default**: SI/imperial units, all timezones, multi-region load board
- **Phone-first**: mobile PWA with live GPS broadcasting (browser geolocation, no app store)
- **Privacy-first**: localhost-only by default, zero telemetry, optional LAN mode
- **ELD-lite**: automatic drive-time trip log per driver

## Stack
- Backend: FastAPI + SQLite (stdlib `sqlite3`, no ORM)
- Frontend: single-page PWA (vanilla JS + HTML, no build step)
- Live tracking: SSE stream + last-known-position REST

## Quick Start

```bash
./run.sh                        # installs deps, boots API on :8779
open http://localhost:8779      # phone PWA (works over LAN with --host 0.0.0.0)
```

Create a driver (PIN), post a load, claim it, press GO — the app broadcasts GPS to the live board until you check in at receiving.

## Layout
- `backend/` — FastAPI app (drivers, loads, GPS, receiving, trip log)
- `mobile/` — PWA: driver login, load board, GPS live view, receiving check-in, trip log
- `tests/` — API smoke tests
- `docs/` — design notes

## API (v1)
| Method | Path | Purpose |
|---|---|---|
| POST | `/api/drivers` | register driver (name + PIN) |
| POST | `/api/login` | login, returns token |
| GET | `/api/loads?status=open` | load board |
| POST | `/api/loads` | post a load (origin, destination, weight, rate) |
| POST | `/api/loads/{id}/claim` | claim a load |
| POST | `/api/loads/{id}/go` | mark in transit |
| POST | `/api/loads/{id}/deliver` | delivered (POD) |
| POST | `/api/gps` | broadcast position (auth) |
| GET | `/api/gps/last/{driver_id}` | last known position |
| GET | `/api/gps/stream` | SSE live tracker |
| POST | `/api/receiving/checkin` | receiving check-in with pickup code |
| GET | `/api/drivers/{id}/log` | ELD-lite trip log |

## Roadmap
See `docs/roadmap.md`.
