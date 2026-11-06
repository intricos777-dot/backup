#!/bin/bash
# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
# Test harness for the lia-inbox collector. Runs the real server, exercises the
# exact contract the Tampermonkey userscript uses, and cleans up after itself.
set -uo pipefail
cd "$HOME/Projects/lia-cli" || exit 1

PORT=47314
export LIA_INBOX_PORT=$PORT
# Fail loudly if the port is taken: otherwise this test silently exercises
# whatever service is already listening (e.g. the real systemd unit) instead
# of the throwaway instance it just launched, and the results are meaningless.
if ss -ltn 2>/dev/null | grep -q ":$PORT "; then
  echo "port $PORT is already in use - stop that listener first" >&2
  exit 1
fi
DIR=/tmp/lia-inbox-test
rm -rf "$DIR"
LIA_INBOX_DIR="$DIR" LIA_INBOX_PORT="$PORT" setsid npx tsx src/inbox-server.ts >/tmp/inbox.log 2>&1 </dev/null &
SRV=$(for _ in $(seq 1 20); do
  p=$(ss -tlnp 2>/dev/null | grep -oE "127.0.0.1:$PORT.*pid=[0-9]+" | grep -oE '[0-9]+$' | head -1)
  [ -n "$p" ] && { echo "$p"; break; }
  sleep 0.3
done)

for i in $(seq 1 40); do
  curl -sf http://127.0.0.1:47314/health >/dev/null 2>&1 && break
  sleep 0.5
done

TOK=$(cat "$DIR/token" 2>/dev/null || echo "")
{
echo "=== server log ==="
cat /tmp/inbox.log
echo "=== token length: ${#TOK} (expect 64 hex chars) ==="
echo "=== 1. health (no auth, as the watchdog calls it) ==="
curl -s http://127.0.0.1:47314/health; echo
echo "=== 2. POST /ideas with NO auth (must be 401) ==="
curl -s -o /dev/null -w 'status=%{http_code}\n' -X POST http://127.0.0.1:47314/ideas \
  -H 'Content-Type: application/json' -d '{"idea":"x"}'
echo "=== 3. POST /ideas with WRONG token (must be 401) ==="
curl -s -o /dev/null -w 'status=%{http_code}\n' -X POST http://127.0.0.1:47314/ideas \
  -H "Authorization: Bearer PLACEHOLDER_WRONG" -H 'Content-Type: application/json' -d '{"idea":"x"}'
echo "=== 4. POST /ideas with correct token (must be 202) ==="
curl -s -w '\nstatus=%{http_code}\n' -X POST http://127.0.0.1:47314/ideas \
  -H "Authorization: Bearer $TOK" -H 'Content-Type: application/json' \
  -d '{"idea":"We just wasted 40 developer-hours because our B2B SaaS onboarding flow has no friction telemetry — the customer reaches value in 11 clicks and we never see where they stall. How much of your pipeline dies in the same blind spot?","url":"https://linkedin.com/feed/update/urn:li:activity:123","author":"Test Founder","captured_at":"2026-09-26T12:00:00Z","source":"linkedin"}'
echo "=== 5. GET /ideas with auth (must list it) ==="
curl -s http://127.0.0.1:47314/ideas -H "Authorization: Bearer $TOK" | head -c 600; echo
echo "=== 6. health now reports count=1 ==="
curl -s http://127.0.0.1:47314/health; echo
echo "=== 7. empty idea rejected (must be 400) ==="
curl -s -w '\nstatus=%{http_code}\n' -X POST http://127.0.0.1:47314/ideas \
  -H "Authorization: Bearer $TOK" -H 'Content-Type: application/json' -d '{"idea":"   "}'
echo "=== 8. malformed JSON rejected (must be 400) ==="
curl -s -w '\nstatus=%{http_code}\n' -X POST http://127.0.0.1:47314/ideas \
  -H "Authorization: Bearer $TOK" -H 'Content-Type: application/json' -d '{not json'
echo "=== 9. non-string idea coerced, not crashing (must be 200) ==="
curl -s -o /dev/null -w 'status=%{http_code}\n' -X POST http://127.0.0.1:47314/ideas \
  -H "Authorization: Bearer $TOK" -H 'Content-Type: application/json' -d '{"idea":12345,"url":null}'
echo "=== 10. oversized body rejected (must be 400) ==="
python3 -c "import json;print(json.dumps({'idea':'A'*300000}))" > /tmp/big.json
curl -s -o /dev/null -w 'status=%{http_code}\n' -X POST http://127.0.0.1:47314/ideas \
  -H "Authorization: Bearer $TOK" -H 'Content-Type: application/json' --data-binary @/tmp/big.json
echo "=== 11. token file is 0600 ==="
stat -c '%a %n' "$DIR/token" "$DIR/ideas.jsonl"
echo "=== 12. unknown path 404 ==="
curl -s -o /dev/null -w 'status=%{http_code}\n' http://127.0.0.1:47314/nope
echo "=== final health ==="
curl -s http://127.0.0.1:47314/health; echo
} > /tmp/inbox-test.out 2>&1

kill $SRV 2>/dev/null
# Kill ONLY this test's process. A broad `pkill -f inbox-server.ts` also
# matches the production systemd unit and knocks the live collector over.
for _ in 1 2 3 4 5; do kill -0 $SRV 2>/dev/null || break; sleep 0.3; done
kill -9 $SRV 2>/dev/null
echo done
