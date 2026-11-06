<!-- Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work -->
# lia-inbox-collector

User service that receives captures from the Tampermonkey Replika bridge
(`bde-security-biometrics/tampermonkey/lia-idea-bridge.user.js`).

Install:

    cp systemd/lia-inbox-collector.service ~/.config/systemd/user/
    systemctl --user daemon-reload
    systemctl --user enable --now lia-inbox-collector.service

First start generates a bearer token at `~/.lia-cli/inbox/token` (mode 0600).
Paste that value into `TOKEN_DEFAULT` in the userscript (or store it via
`GM_setValue("liaToken", ...)`), then reload the Replika tab.

Verify:

    curl -s http://127.0.0.1:4124/health
    npm run test:inbox
    bash test-bridge-contract.sh

Endpoints: `GET /health` (no auth), `GET|POST /ideas` (auth),
`DELETE /ideas/:id` (auth). The bridge posts `{"lines": [...]}` and expects
`200`; a single `{"idea": "..."}` is also accepted.
