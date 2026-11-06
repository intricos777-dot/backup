# BDE Security & Biometrics Overhaul

Root-level biometric authentication for Linux PAM — touchpad (mousepad) behavioural
signatures, facial recognition with liveness detection, and a self-healing PAM stack.

Collaborative work: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode, kilo).

## What This Is

A biometric authentication layer for Linux that gates `sudo`, `login`, `sshd`, and `sddm`
through behavioural biometrics before falling back to password.

| Modality | Mechanism | Liveness | Threshold |
|----------|-----------|----------|-----------|
| Touchpad (mousepad) | Contact pressure, position, timing via `/dev/input/event*` | None (behavioural) | 0.80 Pearson |
| Facial recognition | YuNet detection + SF recognition (128-dim) via camera | Movement-based (2.5s capture) | 0.60 Pearson |

## Architecture

```
/opt/bde/daemon/          # Python daemons (systemd service)
  bde-daemon.py      # Unix-socket daemon, peer-UID auth, Pearson correlation verify
  bde-sensor.py      # Audio FFT sensor (fallback)
  bde-touchpad.py    # Touchpad behavioural sensor
  bde-facerec.py     # Face sensor with liveness detection
/usr/local/bin/          # PAM helpers + enrollment/verify CLIs
  bde-touchpad-auth   # PAM helper (exit 0/1/2)
  bde-touchpad-enroll # Enroll touchpad profile
  bde-touchpad-verify # Test touchpad verification
  bde-facerec         # Face PAM helper
  bde-facerec-enroll  # Enroll face profile
  bde-facerec-verify  # Test face verification
/etc/pam.d/             # PAM stacks
  bde-auth-local      # Local console: no faillock, infinite attempts
  bde-auth-remote     # Remote (sshd): faillock after 3 failures
/var/lib/bde-daemon/    # Enrolled profiles (0600)
  <user>.profile        # Feature vector (binary doubles)
  <user>.meta.json      # Metadata
/usr/local/daemon/      # Sensor modules loaded by PAM helpers
/var/run/bde-daemon.sock # Daemon Unix socket (0660, group shield-admin)
```

## PAM Flow

### Local (`/etc/pam.d/sudo`, `login`, `sddm`) — `bde-auth-local`

```
auth sufficient pam_bde_touchpad.so   # touchpad success -> skip password
auth include   system-auth            # password fallback (infinite attempts)
```

**No faillock.** Local console gets infinite password + biometric attempts.

### Remote (`/etc/pam.d/sshd`) — `bde-auth-remote`

```
auth required  pam_faillock.so preauth   # check lockout
auth sufficient pam_bde_touchpad.so      # touchpad success -> skip password
auth required  pam_faillock.so authfail  # record failure
auth include   system-auth               # password fallback
```

**3-strike faillock.** After 3 failures the account is locked until root resets it.

## Quick Start

```bash
# 1) Install everything (run as root or with passwordless sudo)
sudo install -Dm755 pam/daemon/bde-daemon.py /opt/bde/daemon/bde-daemon.py
sudo install -Dm755 pam/daemon/bde-sensor.py /opt/bde/daemon/bde-sensor.py
sudo install -Dm755 pam/daemon/bde-touchpad.py /opt/bde/daemon/bde-touchpad.py
sudo install -Dm755 pam/daemon/bde-facerec.py /opt/bde/daemon/bde-facerec.py
sudo install -Dm755 pam/modules/bde-touchpad-auth /usr/local/bin/bde-touchpad-auth
sudo install -Dm755 pam/modules/bde-touchpad-enroll /usr/local/bin/bde-touchpad-enroll
sudo install -Dm755 pam/modules/bde-touchpad-verify /usr/local/bin/bde-touchpad-verify
sudo install -Dm755 pam/modules/bde-facerec /usr/local/bin/bde-facerec
sudo install -Dm755 pam/modules/bde-facerec-enroll /usr/local/bin/bde-facerec-enroll
sudo install -Dm755 pam/modules/bde-facerec-verify /usr/local/bin/bde-facerec-verify
sudo install -Dm755 pam/modules/pam_bde_touchpad.so /lib/x86_64-linux-gnu/security/pam_bde_touchpad.so
sudo install -Dm644 pam/modules/bde-auth.pam /etc/pam.d/bde-auth-local
sudo install -Dm644 pam/modules/bde-auth.pam /etc/pam.d/bde-auth-remote

# 2) Create state dir
sudo mkdir -p /var/lib/bde-daemon
sudo chown $USER:$USER /var/lib/bde-daemon
sudo chmod 700 /var/lib/bde-daemon

# 3) Enroll touchpad (touch the touchpad during each capture)
BDE_TOUCHPAD_DEV=/dev/input/event10 bde-touchpad-enroll $USER --samples 5
sudo cp /home/$USER/.bde-daemon/$USER.profile /var/lib/bde-daemon/
sudo cp /home/$USER/.bde-daemon/$USER.meta.json /var/lib/bde-daemon/

# 4) Enroll face (move your head during the 2.5s liveness capture)
bde-facerec-enroll $USER --samples 3
sudo cp /home/$USER/.bde-daemon/$USER.profile /var/lib/bde-daemon/

# 5) Test verification
bde-touchpad-verify $USER --threshold 0.80
bde-facerec-verify $USER --threshold 0.60

# 6) Wire into PAM (add to TOP of each service file)
# /etc/pam.d/sudo, /etc/pam.d/login, /etc/pam.d/sddm:  auth include bde-auth-local
# /etc/pam.d/sshd:                                     auth include bde-auth-remote
```

## Self-Healing Wrapper

`scripts/bde-heal.sh` — run via cron or systemd timer to auto-heal the biometrics stack:

```bash
# Check daemon, PAM config, module files, and profiles; fix or report issues
sudo bash scripts/bde-heal.sh --check          # report only
sudo bash scripts/bde-heal.sh --fix            # auto-fix what it can
sudo bash scripts/bde-heal.sh --watch          # continuous watch mode
```

Add to root crontab:
```
*/5 * * * * /home/$USER/repos/bde-security-biometrics/scripts/bde-heal.sh --fix
```

## Security Notes

- **Touchpad and face recognition are convenience signals, not sole security gates.** They measure behaviour/geometry, not identity. Always keep password fallback.
- **Face liveness is movement-based.** A high-quality video replay can still defeat it.
- **Profiles are stored locally** with 0600 permissions. No cloud, no external telemetry.
- **Local console has infinite attempts** (no faillock) to prevent lockouts.
- **Remote SSH is protected by faillock** after 3 failures.
- Keep a root shell open when editing PAM files — a misconfigured PAM stack can lock you out.

## Files Added in This Revision

- `pam/daemon/bde-facerec.py` — face sensor with movement liveness
- `pam/modules/bde-facerec`, `bde-facerec-enroll`, `bde-facerec-verify` — face PAM helper + CLIs
- `pam/modules/bde-touchpad-auth`, `bde-touchpad-enroll`, `bde-touchpad-verify` — touchpad PAM helper + CLIs
- `pam/modules/pam_bde_touchpad.c` — compiled PAM .so module wrapping the touchpad helper
- `pam/modules/bde-auth.pam` — dual-stack PAM config (local + remote)
- `scripts/bde-heal.sh` — self-healing / self-debugging wrapper
- `models/` — YuNet + SF ONNX face models
- `docs/pam-bde-integration.md`, `docs/discriminative-measurements.md` — integration + honest security assessment

## Debugging

```bash
# Check daemon status
systemctl status bde-daemon

# Test touchpad capture directly
BDE_TOUCHPAD_DEV=/dev/input/event10 python3 pam/daemon/bde-touchpad.py

# Test face capture directly
python3 pam/daemon/bde-facerec.py

# Verify PAM module symbol
sudo pamtester sudo $USER authenticate

# Run self-healer
bash scripts/bde-heal.sh --check --verbose
```

## License

Living Sin Proprietary License (LSPL-1.0). See LICENSE file.
