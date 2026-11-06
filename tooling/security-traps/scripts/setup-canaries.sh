#!/usr/bin/env bash
set -euo pipefail
# User-level canary/trap setup (no sudo). Creates obvious decoy files and a tripwire hash manifest.
# Safe for a desktop home directory; does NOT open ports or modify system config.

BASE="${HOME}/kilo-security-traps/canaries"
STAMP="$(date -u +%Y%m%dT%H%M%SZ)"
mkdir -p "$BASE/fake-aws" "$BASE/fake-ssh" "$BASE/fake-app"

# Fake credentials — intentionally invalid, clearly labeled
cat > "$BASE/fake-aws/credentials" <<'EOF'
# KILO CANARY — NOT REAL CREDENTIALS
[default]
aws_access_key_id = AKIAKILOCANARY000000
aws_secret_access_key = KILO_CANARY_NOT_A_REAL_SECRET_aaaaaaaaaaaaaaaa
EOF

cat > "$BASE/fake-ssh/id_ed25519_canary" <<'EOF'
-----BEGIN OPENSSH PRIVATE KEY-----
KILO-CANARY-NOT-A-REAL-KEY-DO-NOT-USE
-----END OPENSSH PRIVATE KEY-----
EOF
chmod 600 "$BASE/fake-ssh/id_ed25519_canary"

cat > "$BASE/fake-app/.env.production" <<'EOF'
# KILO CANARY
DATABASE_URL=postgres://canary:canary@127.0.0.1:5432/canary
STRIPE_SECRET_KEY=sk_live_KILO_CANARY_NOT_REAL
EOF

# Manifest for manual integrity checks
( cd "$BASE" && find . -type f ! -name manifest.sha256 -print0 | sort -z | xargs -0 sha256sum ) > "$BASE/manifest.sha256"
echo "canary_created_utc=$STAMP" > "$BASE/.canary-stamp"
echo "Created canaries under $BASE"
echo "Check integrity: (cd $BASE && sha256sum -c manifest.sha256)"
echo "Optional: monitor access via auditd key 'kilo_canary' (see configs/audit.rules, requires sudo)."
