<!-- Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work -->
# Earthnet Auto-Connect

## Activation
1. Install edge client binary to `/opt/sen/ground/isp/edge/earthnet-edge`
2. Create config at `/etc/sen/edge-config.json`
3. Enable systemd unit:
   sudo cp ground/isp/systemd/earthnet-edge.service /etc/systemd/system/
   sudo systemctl daemon-reload
   sudo systemctl enable --now earthnet-edge
4. Install NM dispatcher hook:
   sudo cp ground/isp/nm/dispatcher.sh /etc/NetworkManager/dispatcher.d/99-earthnet-auto-connect
   sudo chmod +x /etc/NetworkManager/dispatcher.d/99-earthnet-auto-connect

## Behavior
- On boot / connectivity loss, NM dispatcher checks for active ISP.
- If none found, Earthnet edge client auto-connects.
- If an active ISP exists, Earthnet stays offline to avoid conflict.

## Manual Control
- Connect: POST /v1/edge/connect
- Disconnect: POST /v1/edge/disconnect
- Status: GET /v1/edge
