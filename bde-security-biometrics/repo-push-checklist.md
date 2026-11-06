<!-- Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work -->
# Repo Push Checklist

Status as of 2026-09-29. Each box reflects a check that was actually run, not an
assumption. Two items remain open and say why.

## Contents
- [x] `README.md` is accurate and all referenced directories/files exist
      — every repo path it names is present. `/var/lib/bde-daemon/` is a runtime
      path created by the installer, not a repo path, so it is not a miss.
- [x] `docs/garuda-repo-setup.md` contains the exact `pacman.conf` repo block
      — `[bde-security-biometrics]` block with `SigLevel = Required
      DatabaseOptional`. Was `Optional TrustAll`, which accepted any signature
      or none at all. Now fails closed, and the doc spells out how to trust the
      key (`pacman-key --add` plus `--lsign-key`, and to check the
      fingerprint before trusting it).
- [x] `docs/kali-repo-setup.md` contains the exact `sources.list.d` line
- [x] `docs/pam-bde-integration.md` documents PAM stack edits for all target
      services — sudo, login, and KDE/GDM are each covered
- [x] `aur/PKGBUILD` install paths match the actual file locations in the repo
      — was broken: `source=()` used flat filenames that do not exist and
      `../` paths that escape `$srcdir`, `install=` pointed at a
      `bde-security-biometrics.install` file that was never created, and
      `depends` listed `python-requests` (never imported) while omitting
      `python-numpy` / `python-sounddevice`. All 11 source paths and all 14
      install paths now resolve.
- [ ] `scripts/install-bde.sh` has been tested on a clean system
      — **NOT VERIFIED.** The script needs root (`sudo install` into `/opt`,
      `/etc/pam.d`, `systemctl enable`) and touches the live PAM stack, so it
      was not run. Its dead `/home/livings/workspace` path is fixed and it delegates
      environment setup to `scripts/bootstrap-venv.sh`, which *was* run
      successfully. The system-level half remains untested by design.
- [x] No secrets, keys, or tokens committed
      — scanned every tracked file for private-key blocks, api-key/secret/token
      assignments. Clean.
- [x] Git tags match `pkgver` in `aur/PKGBUILD` (`v1.0.0`, etc.)
      — `pkgver=1.0.0`, tag `v1.0.0` created.

## Package signing

Clients now require signatures (`Required DatabaseOptional`). For that to be
satisfiable, the repo must actually publish signed artifacts, so:

- `scripts/sign-repo.sh` builds the package, signs it and the repo database
  with `repo-add --sign`, then **verifies every `.sig` exists before it will
  publish**. It refuses to run at all without a GPG secret key, rather than
  emitting an unsigned repo that clients would correctly reject.
- It sets `BUILDENV=... sign` explicitly, overriding the `!sign` that ships in
  `/etc/makepkg.conf`, so signing does not depend on a root-owned global config
  or a `~/.makepkg.conf` that may not exist.
- Both `docs/garuda-repo-setup.md` and `docs/kali-repo-setup.md` were updated.
  The Kali doc now pins trust with `signed-by=`, so a package signed by any
  other key in the system keyring is rejected rather than silently accepted.

## Open, and why

1. **No signing key exists yet, and the repo host does not resolve.**
   `repo.intricos777-dot.com` has no DNS record from this machine, and
   `gpg --list-secret-keys` is empty. So the docs now describe the correct
   target state, but nothing is published yet and no client could install from
   this repo even before the SigLevel change. To go live:
   ```bash
   gpg --full-generate-key
   BDE_PUBLISH_DIR=/path/to/webroot ./scripts/sign-repo.sh
   ```
   Keep the private key offline after generating it. Publish the public half at
   `<repo-url>/bde-key.asc` and put its fingerprint in the README so users have
   something to check the downloaded key against.
2. **`sha256sums=('SKIP' ...)`** for all 11 local sources. Fine for a local
   build from a git checkout, but the package does not verify its own inputs.
   Compute real sums for a release tarball build.

## Third-party code

No other coder's source is in this repository. The vendored `.venv/` tree that
used to be committed has been removed from the working tree **and** from git
history. Its two dependencies are now *declared* in `requirements.txt` and
fetched from PyPI at install time by `scripts/bootstrap-venv.sh`, verified
working at the same pinned versions (numpy 2.4.6, sounddevice 0.5.6). Fetching
a dependency is not the same as redistributing it, so nothing of anyone else's
is stored here.

## Commands
```bash
git status --short
git diff --stat
git log --oneline -5
```
