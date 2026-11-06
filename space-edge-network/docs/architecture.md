<!-- Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work -->
# Architecture

## Satellite Chain
- Birds are tagged with `chain_id`.
- Telemetry feeds into `POST /v1/satellites` and `health` field.
- Reactivation status tracked via `status`.

## Servicing Drones
- Drone models include range, payload, home station.
- Missions link `drone_id` to optional `satellite_id`.
- Mission states: planned -> active -> completed/failed.

## Ground/ISP
- Ground stations expose uplink/downlink pairs.
- Edge routing stub picks uplink by proximity.
- Auth/routing later via polsia-cli identity hooks.
