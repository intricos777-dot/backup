#!/usr/bin/env bash
# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
# Build and publish the signed Arch repository.
#
# Produces the signature files that make `SigLevel = Required` in
# docs/garuda-repo-setup.md meaningful:
#
#   <pkg>.pkg.tar.zst.sig   detached signature per package
#   <db>.db.sig             detached signature per repo database
#
# If this script is skipped, clients using Required will correctly refuse to
# install anything. That is the intended fail-closed behaviour, not a bug.
set -euo pipefail

REPO_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
BUILD_DIR="${BDE_REPO_BUILD_DIR:-$REPO_DIR/.repo-build}"
OUTPUT_DIR="${BDE_REPO_OUT:-$REPO_DIR/.repo-out}"
PUBLISH_DIR="${BDE_PUBLISH_DIR:-}"

if ! command -v makepkg >/dev/null 2>&1; then
  echo "ERROR: makepkg not found. Install the base-devel group." >&2
  exit 1
fi
if ! command -v repo-add >/dev/null 2>&1; then
  echo "ERROR: repo-add not found (package 'pacman')." >&2
  exit 1
fi

# ── Require a signing key ────────────────────────────────────────────────
# Refuse to build anything publishable without one. Signing needs a secret
# key; without it repo-add --sign silently produces unsigned output, which
# would ship a repo that clients are right to reject.
SIGN_KEY="${GPGKEY:-$(gpg --list-secret-keys --keyid-format=long 2>/dev/null |
  awk '/^sec/{print $2; exit}')}"

if [ -z "${SIGN_KEY:-}" ]; then
  cat >&2 <<'EOF'
ERROR: no GPG secret key found, so nothing can be signed.

Create one, then re-run:

  gpg --full-generate-key
  git config user.signingkey <FINGERPRINT>

Or point at an existing key:

  GPGKEY=<FINGERPRINT> ./scripts/sign-repo.sh

Refusing to produce an unsigned repository: clients configured with
SigLevel = Required will reject it, and an unsigned repo served over HTTPS
gives no authenticity guarantee at all.
EOF
  exit 1
fi

echo "=== BDE signed repo build ==="
echo "  signing key: $SIGN_KEY"
echo "  build dir:   $BUILD_DIR"
echo "  output dir:  $OUTPUT_DIR"

rm -rf "$BUILD_DIR" "$OUTPUT_DIR"
mkdir -p "$BUILD_DIR" "$OUTPUT_DIR"

# ── Build ────────────────────────────────────────────────────────────────
# BUILDENV overrides /etc/makepkg.conf, which on most systems ships !sign.
# We do not need to edit /etc (that needs root) and we do not want signing to
# depend on a global config that another admin could change.
echo "[*] Building package (signed)..."
cp -r "$REPO_DIR/aur" "$BUILD_DIR/aur"
(
  cd "$BUILD_DIR/aur"
  # shellcheck disable=SC2086
  env GPGKEY="$SIGN_KEY" BUILDENV="$(printf '%s' "${BUILDENV:-}" | sed 's/!\{0,1\}sign//') sign" \
    makepkg -f --noconfirm --cleanbuild
)

# ── Collect and sign ─────────────────────────────────────────────────────
echo "[*] Collecting artifacts..."
shopt -s nullglob
packages=("$BUILD_DIR"/aur/*.pkg.tar.zst)
if [ ${#packages[@]} -eq 0 ]; then
  echo "ERROR: no package produced by makepkg." >&2
  exit 1
fi
mv "${packages[@]}" "$OUTPUT_DIR/"

echo "[*] Signing packages and building signed repo database..."
# repo-add signs both the database and each package it adds.
GPGKEY="$SIGN_KEY" repo-add --sign "$OUTPUT_DIR/"*.pkg.tar.zst

# ── Verify what we are about to publish ──────────────────────────────────
echo "[*] Verifying signatures..."
missing=0
for f in "$OUTPUT_DIR"/*.pkg.tar.zst; do
  if [ ! -f "$f.sig" ]; then
    echo "  MISSING SIGNATURE: $(basename "$f")" >&2
    missing=1
  fi
done
if [ "$missing" -ne 0 ]; then
  echo "ERROR: refusing to publish. Every package needs a .sig." >&2
  exit 1
fi
for f in "$OUTPUT_DIR"/*.db; do
  if [ ! -f "$f.sig" ]; then
    echo "  MISSING DB SIGNATURE: $(basename "$f")" >&2
    missing=1
  fi
done
[ "$missing" -eq 0 ] || { echo "ERROR: refusing to publish unsigned database." >&2; exit 1; }

echo ""
echo "=== Signed repository built and verified ==="
ls -1 "$OUTPUT_DIR" | sed 's/^/  /'
echo ""
echo "Signatures present. Clients using 'SigLevel = Required' will now accept these."

if [ -n "$PUBLISH_DIR" ]; then
  echo ""
  echo "[*] Publishing to $PUBLISH_DIR ..."
  mkdir -p "$PUBLISH_DIR"
  cp -a "$OUTPUT_DIR"/. "$PUBLISH_DIR"/
  echo "[*] Published. The key must also be served at:"
  echo "      <repo-url>/bde-key.asc"
  gpg --armor --export "$SIGN_KEY" > "$PUBLISH_DIR/bde-key.asc"
  chmod 644 "$PUBLISH_DIR/bde-key.asc"
  echo "      wrote $PUBLISH_DIR/bde-key.asc"
fi
