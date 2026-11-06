<!-- Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work -->
# Running the faucet publicly

Decision: **Cloudflare Tunnel.** No inbound ports, no port forwarding, no
public IP. The box makes an outbound connection and Cloudflare terminates TLS
on its edge. `firewalld` needs no new rule — that is the main reason to prefer
this over a Caddy reverse proxy on a domain.

## The thing to understand first

The per-IP rate limiter is **not** a money control. It is keyed on client IP,
and the code reads that IP from `X-Forwarded-For` when `TRUST_PROXY=true`.
A caller with a script simply presents a fresh address per request; IP
limiting never comes into play, and `checkCooldown` only stops one address
claiming twice in 30 minutes. Unlimited fresh addresses means unlimited
legitimate first claims.

The controls that actually bound loss are the two money limits, both
implemented and tested in `test/budget.test.js`:

| Control | Env var | Property |
|---|---|---|
| Daily ceiling | `FAUCET_DAILY_CEILING_BCH` | Holds across all addresses and all source IPs. Resets 00:00 UTC. |
| Per-address lifetime cap | `FAUCET_ADDRESS_LIFETIME_CAP_BCH` | Total an address may ever claim. Makes address rotation non-free. |

Both are opt-in — `0` means unbounded, and the server logs a warning at boot
when either is unset. **Do not put this on the network with either at 0.**

Sensible starting values, already in `.env.example`:

    FAUCET_MIN_CLAIM_BCH=0.001          # 200 claims to exhaust the daily ceiling
    FAUCET_DAILY_CEILING_BCH=0.2        # worst case in one day: 0.2 BCH
    FAUCET_ADDRESS_LIFETIME_CAP_BCH=0.003  # 3 claims per address, ever

Watch `claimedTodayBch` and `dailyRemainingBch` in `GET /api/status` for a few
days, then raise the ceiling if real traffic warrants it. Lower the claim size
instead of raising the ceiling if you want more claims for the same exposure.

## Why the refusal response is shaped the way it is

When a budget is exhausted, the API returns the **ceiling** but never the
remaining balance of the shared pot. "0.0004 BCH left today" is a progress bar
for someone draining it; "daily limit is 0.2 BCH" is not. Same information for
you, none of it useful to an attacker.

## Setup

    # 1. Install cloudflared (needs sudo — your call)
    sudo pacman -S cloudflared

    # 2. Authorise once, in a browser
    cloudflared tunnel login

    # 3. Create a named tunnel
    cloudflared tunnel create bch-faucet
    cloudflared tunnel list          # note the UUID

    # 4. Point the tunnel at the faucet and map a hostname
    #    (the hostname needs a DNS record in your Cloudflare zone)
    cloudflared tunnel route dns bch-faucet faucet.example.com

    # 5. Configure the tunnel
    mkdir -p ~/.cloudflared
    cat > ~/.cloudflared/config.yml <<'EOF'
    tunnel: <UUID>
    credentials-file: /home/livings/.cloudflared/<UUID>.json
    ingress:
      - hostname: faucet.example.com
        service: http://127.0.0.1:3401
      - service: http_status:404
    EOF
    chmod 600 ~/.cloudflared/config.yml

    # 6. Edit the unit: put the real UUID in the named-tunnel ExecStart and
    #    comment out the quick-tunnel line
    cp ~/Projects/bch-faucet/deploy/bch-faucet-tunnel.service ~/.config/systemd/user/
    cp ~/Projects/bch-faucet/deploy/bch-faucet.service ~/.config/systemd/user/

    # 7. Secrets: 0600, outside git, same pattern as the coordination server
    install -m 600 /dev/null ~/.config/bch-faucet/faucet.env
    $EDITOR ~/.config/bch-faucet/faucet.env   # BCH_RPC_PASSWORD, SWEEP_DESTINATION, etc.

    # 8. Point the unit at the secret file (it reads %h/Projects/bch-faucet/.env
    #    by default, and that path is inside the repo)
    #    -> change EnvironmentFile= to %h/.config/bch-faucet/faucet.env

    # 9. Enable
    systemctl --user daemon-reload
    systemctl --user enable --now bch-faucet.service bch-faucet-tunnel.service
```

The `EnvironmentFile` change in step 8 matters: the default unit reads
`.env` from inside the repository, which is exactly the arrangement that put
secrets in git history in three other repos this week.

## Verify before you trust it

    curl -s localhost:3401/api/status | jq          # claimedTodayBch, dailyRemainingBch
    journalctl --user -u bch-faucet | grep -i warn  # must show NO ceiling warnings
    systemctl --user is-active bch-faucet-tunnel

Then confirm from outside that the hostname serves the frontend over HTTPS and
that `http://` redirects. Cloudflare's edge handles both.

## Sweeping

Automatic after each claim, to `SWEEP_DESTINATION`, on a 5-minute cooldown —
as you chose. The destination must be a valid BCH address or the process
refuses to start, and sweeping is inert while `SWEEP_ENABLED=false`.

Worth knowing: sweeping moves real funds to a Coinbase deposit address, which
means the hot wallet's balance trails claims by up to the threshold and the
sweep cooldown. A cold wallet is the better destination if the balance is
ever more than you would want exposed locally — and the ceiling above is what
you rely on in the meantime.

## Hardening not yet done

Proof-of-work per claim is the standard next control and is **not** in this
code. It makes bulk claiming cost an attacker real CPU rather than being
merely inconvenient. Worth adding before the faucet carries meaningful value.
