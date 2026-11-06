<!-- Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work -->
# Quantum Loop

Distributed compute fabric: link two or more machines to pool CPU/GPU resources.
Real transport, real scheduling, real resource accounting — no quantum claims beyond the name.

## Modules
- `core/transport` — node discovery, encrypted channel, heartbeat
- `core/resource` — CPU/GPU enumeration, allocation, reservation
- `core/scheduler` — task distribution, work stealing, failover
- `core/security` — node auth, attestation, encrypted state
- `cli` — local agent + remote attach
- `deploy` — systemd user service
- `tests` — unittest suite

## Earthnet Satellite Integration

The **earthnet** subsystem provides satellite backhaul via `/opt/sen/ground/isp/edge/earthnet-edge`:
- `--auto-connect` — Establishes satellite tunnel interface (`ensat0`)
- `--daemon` — Continuous monitoring for satellite availability
- Creates virtual TUN interface for IP-over-satellite transport

Connection config at `/etc/sen/edge-config.json`:
```json
{
  "uplink": "earthnet",
  "chain_id": "default",
  "auto_connect": true,
  "encryption": "aes256-gcm"
}
```

## Status
Private. Scaffold complete. Satellite interface ready.
- `core/transport/node.py` ✅
- `core/transport/channel.py` ✅
- `core/resource/pool.py` ✅
- `core/scheduler/dispatcher.py` ✅
- `core/security/attestation.py` ✅
- `cli/ql-agent.py` ✅
- `tests/test_quantum_loop.py` ✅ (all 5 tests passing)