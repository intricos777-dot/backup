#!/bin/bash
# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
# Contract test: replay EXACTLY what the Replika Tampermonkey bridge sends.
#
#   GM_xmlhttpRequest({
#     method: "POST", url: API + "/ideas", timeout: 8000,
#     headers: { "Content-Type": "application/json", Authorization: "Bearer " + TOKEN },
#     data: JSON.stringify({ lines: lines }),
#   })
#
# and the bridge only advances its ack pointer when it sees 200 or 202, and
# only logs "N lines filed" on 200. So: payload shape, status code, and the
# absence of the hardcoded token all matter here.
set -uo pipefail
cd "$HOME/Projects/lia-cli" || exit 1

PORT=47324
export LIA_INBOX_PORT=$PORT
# Fail loudly if the port is taken: otherwise this test silently exercises
# whatever service is already listening (e.g. the real systemd unit) instead
# of the throwaway instance it just launched, and the results are meaningless.
if ss -ltn 2>/dev/null | grep -q ":$PORT "; then
  echo "port $PORT is already in use - stop that listener first" >&2
  exit 1
fi
DIR=/tmp/lia-bridge-contract
rm -rf "$DIR"
LIA_INBOX_DIR="$DIR" LIA_INBOX_PORT="$PORT" setsid npx tsx src/inbox-server.ts >/tmp/bc.log 2>&1 </dev/null &
for i in $(seq 1 40); do
  curl -sf http://127.0.0.1:47324/health >/dev/null 2>&1 && break
  sleep 0.5
done
TOK=$(cat "$DIR/token" 2>/dev/null || echo "")

# Resolve the REAL server PID by which process holds the port.
#
# `setsid npx tsx ... &` forks, so $! is the PID of the setsid wrapper, not
# the node process actually listening. Killing that leaves the real server
# running and the port occupied, so the NEXT run aborts with "port already
# in use" -- and an orphaned test server then keeps holding the port.
#
# Note this must be scoped to the test port ONLY. A broad `pkill -f
# inbox-server.ts` also matches the production systemd unit on 4124 and would
# take the live collector down. Matching on the listening port cannot do that.
SRV=""
for _ in $(seq 1 20); do
  SRV=$(ss -tlnp 2>/dev/null | grep -oE "127.0.0.1:$PORT.*pid=[0-9]+" | grep -oE '[0-9]+$' | head -1)
  [ -n "$SRV" ] && break
  sleep 0.3
done
if [ -z "$SRV" ]; then
  echo "could not find the PID listening on $PORT -- leaking it" >&2
fi

{
echo "=== 1. EXACT bridge replay: {lines:[...]} must return 200 ==="
curl -s -w '\nstatus=%{http_code}\n' -X POST http://127.0.0.1:47324/ideas \
  -H "Content-Type: application/json" -H "Authorization: Bearer $TOK" \
  -d '{"lines":["Replika line one — a genuinely interesting observation about onboarding friction.","Replika line two.","Replika line three."]}'

echo "=== 2. all three lines filed as separate records ==="
curl -s http://127.0.0.1:47324/ideas -H "Authorization: Bearer $TOK" \
  | python3 -c "import json,sys; d=json.load(sys.stdin); print('count:',d['count']); [print('  -',i['idea'][:50],'| batch',i['batch_id']) for i in d['ideas']]"

echo "=== 3. second batch, same shape ==="
curl -s -o /dev/null -w 'status=%{http_code}\n' -X POST http://127.0.0.1:47324/ideas \
  -H "Content-Type: application/json" -H "Authorization: Bearer $TOK" \
  -d '{"lines":["new line"]}'

echo "=== 4. health count now 4 ==="
curl -s http://127.0.0.1:47324/health; echo

echo "=== 5. empty lines array rejected (400, not a silent 200) ==="
curl -s -o /dev/null -w 'status=%{http_code}\n' -X POST http://127.0.0.1:47324/ideas \
  -H "Content-Type: application/json" -H "Authorization: Bearer $TOK" -d '{"lines":[]}'

echo "=== 6. array of blank/whitespace lines rejected (400) ==="
curl -s -o /dev/null -w 'status=%{http_code}\n' -X POST http://127.0.0.1:47324/ideas \
  -H "Content-Type: application/json" -H "Authorization: Bearer $TOK" -d '{"lines":["","   ","\n"]}'

echo "=== 7. mixed valid/blank keeps the valid ones ==="
curl -s -w '\nstatus=%{http_code}\n' -X POST http://127.0.0.1:47324/ideas \
  -H "Content-Type: application/json" -H "Authorization: Bearer $TOK" \
  -d '{"lines":["","real content here",""]}'

echo "=== 8. single {idea} shape still works (compatibility for non-batch clients) ==="
curl -s -w '\nstatus=%{http_code}\n' -X POST http://127.0.0.1:47324/ideas \
  -H "Content-Type: application/json" -H "Authorization: Bearer $TOK" \
  -d '{"idea":"a single idea","author":"Somebody"}'

echo "=== 9. the OLD committed token must now be rejected ==="
curl -s -o /dev/null -w 'status=%{http_code}\n' -X POST http://127.0.0.1:47324/ideas \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer 000000000000000000000000000000000000000000000000" \
  -d '{"lines":["should be rejected"]}'

echo "=== 10. nothing leaked into the log ==="
grep -c 'replika\|Replika' /tmp/bc.log || true
echo "=== server log ==="
cat /tmp/bc.log
} > /tmp/bc.out 2>&1

kill $SRV 2>/dev/null
# Kill ONLY this test's process. A broad `pkill -f inbox-server.ts` also
# matches the production systemd unit and knocks the live collector over.
for _ in 1 2 3 4 5; do kill -0 $SRV 2>/dev/null || break; sleep 0.3; done
kill -9 $SRV 2>/dev/null
echo done
