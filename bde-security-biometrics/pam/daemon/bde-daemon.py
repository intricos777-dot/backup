#!/usr/bin/env python3
# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
"""
BDE Bioelectrical Daemon
Unix-domain socket server for biometric enrollment + challenge/response.
"""
import os
import json
import hashlib
import hmac
import signal
import socket
import sys
import struct
import pwd
from pathlib import Path
import socketserver
import threading

# The daemon runs as a SYSTEM service (root, WantedBy=multi-user.target), so it
# cannot place its socket in a per-user runtime dir. The old default
# /run/user/1000/bde-daemon.sock was wrong twice over: root has no business
# writing into uid 1000's runtime directory, and it hardcoded the uid of the
# retired 'sin' account. A system-wide socket path is the correct location, and
# access is controlled by the socket mode plus peer credentials.
SOCKET_PATH = os.environ.get("BDE_SOCK", "/run/bde-daemon.sock")

# Correlation floor for a match. Env-tunable so it can be raised without a
# rebuild if the accepted operating point needs to be tightened.
THRESHOLD = float(os.environ.get("BDE_THRESHOLD", "0.85"))

# Identities that may EVER be enrolled, comma-separated. Defaults to the admin
# account. This makes "enroll only me" a property of the code rather than a
# matter of remembering not to enroll anyone else: a second account appearing
# on the host cannot be enrolled by accident, and enrollment of anything but
# these names is refused even when the caller is root.
ALLOWED_IDENTITIES = {
    i.strip()
    for i in os.environ.get("BDE_ALLOWED_IDENTITY", "livings").split(",")
    if i.strip()
}

def get_state_dir() -> Path:
    primary = Path("/var/lib/bde-daemon")
    fallback = Path.home() / ".bde-daemon"
    try:
        primary.mkdir(parents=True, exist_ok=True)
        primary.chmod(0o700)
        return primary
    except PermissionError:
        fallback.mkdir(parents=True, exist_ok=True)
        fallback.chmod(0o700)
        return fallback

STATE_DIR = None
SECRET_FILE = None

def ensure_state():
    global STATE_DIR, SECRET_FILE
    STATE_DIR = get_state_dir()
    SECRET_FILE = STATE_DIR / "secret.bin"
    if not SECRET_FILE.exists():
        SECRET_FILE.write_bytes(os.urandom(32))
        SECRET_FILE.chmod(0o600)

def enroll(identity: str, payload: bytes) -> dict:
    ref = hashlib.sha256(payload).hexdigest()[:32]
    profile = STATE_DIR / f"{identity}.profile"
    profile.write_bytes(payload)
    profile.chmod(0o600)
    return {"status": "enrolled", "identity": identity, "ref": ref}

def verify(identity: str, payload: bytes) -> dict:
    """Compare a live feature vector against the enrolled profile.

    The previous revision compared HMACs:
        mac = hmac.new(secret, stored, sha256).hexdigest()
        probe = hmac.new(secret, payload, sha256).hexdigest()
        if hmac.compare_digest(mac, probe): granted
    That is exact byte equality. Two separate physical captures are never
    byte-identical, so this could only ever return "mismatch" -- verification
    was structurally impossible. A feature comparison belongs here instead:
    Pearson correlation against the enrolled vector, the same measure
    verify_correlation() and bde-auth already use.
    """
    profile = STATE_DIR / f"{identity}.profile"
    if not profile.exists():
        return {"status": "denied", "reason": "no_profile"}
    stored = profile.read_bytes()
    if not stored or not payload:
        return {"status": "denied", "reason": "empty_sample"}
    if len(stored) != len(payload):
        return {"status": "denied", "reason": "feature_mismatch",
                "stored_len": len(stored), "live_len": len(payload)}
    return verify_correlation(stored.hex(), payload.hex(), THRESHOLD)

def verify_correlation(stored_hex: str, live_hex: str, threshold=0.85) -> dict:
    try:
        stored = bytes.fromhex(stored_hex)
        live = bytes.fromhex(live_hex)
        stored_arr = list(struct.unpack(f"{len(stored)//8}d", stored))
        live_arr = list(struct.unpack(f"{len(live)//8}d", live))
        if len(stored_arr) != len(live_arr):
            return {"status": "denied", "reason": "feature_mismatch"}
        n = len(stored_arr)
        mean_s = sum(stored_arr) / n
        mean_l = sum(live_arr) / n
        cov = sum((s - mean_s) * (l - mean_l) for s, l in zip(stored_arr, live_arr)) / n
        std_s = (sum((s - mean_s) ** 2 for s in stored_arr) / n) ** 0.5
        std_l = (sum((l - mean_l) ** 2 for l in live_arr) / n) ** 0.5
        if std_s == 0 or std_l == 0:
            return {"status": "denied", "reason": "zero_variance"}
        corr = cov / (std_s * std_l)
        if corr >= threshold:
            return {"status": "granted", "correlation": round(corr, 4)}
        return {"status": "denied", "reason": "low_correlation", "correlation": round(corr, 4)}
    except Exception as e:
        return {"status": "error", "reason": str(e)}

def _capture_signature() -> dict:
    """Load a sensor module and capture a signature.

    The sensor files are named bde-touchpad.py and bde-sensor.py. Those are not
    importable module names -- Python identifiers cannot contain '-' -- so the
    old `from bde_touchpad import capture_signature` could never succeed, and
    capture always failed with "No module named 'bde_touchpad'". Load them by
    file path with importlib instead of relying on sys.path.
    """
    import importlib.util

    here = Path(__file__).resolve().parent
    errors = []
    for filename in ("bde-touchpad.py", "bde-sensor.py", "bde-facerec.py"):
        path = here / filename
        if not path.exists():
            errors.append(f"{filename}: not found")
            continue
        try:
            spec = importlib.util.spec_from_file_location(
                filename.replace("-", "_").removesuffix(".py"), path
            )
            if spec is None or spec.loader is None:
                errors.append(f"{filename}: no loader")
                continue
            module = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(module)
            sig = module.capture_signature()
            if sig:
                return sig
            errors.append(f"{filename}: returned no signature")
        except Exception as exc:
            errors.append(f"{filename}: {exc}")
    raise RuntimeError("; ".join(errors) or "no sensor available")


class BDEHandler(socketserver.BaseRequestHandler):
    def _peer_uid(self):
        """Resolve the uid of the process on the other end of the socket.

        SO_PEERCRED is the only trustworthy identity here. Without it the
        daemon accepted any local connection, so any process running as any
        user could call action=enroll with identity=livings and overwrite the
        enrolled profile -- then satisfy its own verification. Peer credentials
        make the claimed identity checkable against the real caller.
        """
        try:
            creds = self.request.getsockopt(
                socket.SOL_SOCKET, socket.SO_PEERCRED, struct.calcsize("3i")
            )
            pid, uid, gid = struct.unpack("3i", creds)
            return uid
        except Exception:
            return None

    def _authorised(self, action: str, identity: str) -> tuple:
        """Decide whether this peer may perform action for identity.

        Root (PAM, running as uid 0) may do anything. A non-root peer may only
        act on its OWN profile. Enrollment is never allowed for a non-root
        peer: self-enrolling is the exact primitive that lets an attacker
        install their own signature as someone else's.

        `capture` is exempt: it reads the local sensor and carries no identity,
        and bde-enroll (which runs as the user, not as root) must be able to
        call it. Reaching this code at all already required opening the socket,
        whose mode is the access control.
        """
        if action == "capture":
            return True, "capture"
        uid = self._peer_uid()
        if uid is None:
            return False, "cannot_determine_peer"
        if uid == 0:
            return True, "root"
        try:
            target = pwd.getpwnam(identity).pw_uid
        except KeyError:
            return False, "unknown_identity"
        if uid != target:
            return False, "peer_uid_mismatch"
        # enroll writes the stored profile, so it is root-only: self-enrolling
        # is exactly the primitive that lets an attacker install their own
        # signature as someone else's. verify_correlation is deliberately NOT
        # gated: it is a pure comparison of two vectors the caller already
        # supplied and reads no profile, so restricting it protects nothing.
        if action == "enroll":
            return False, "enroll_requires_root"
        return True, "self"

    def handle(self):
        try:
            data = self.request.recv(65536)
            if not data:
                return
            text = data.decode("utf-8", errors="ignore")
            if text.startswith("GET "):
                body = json.dumps({"status": "ok", "socket": SOCKET_PATH}).encode()
                resp = (
                    "HTTP/1.1 200 OK\r\n"
                    "Content-Type: application/json\r\n"
                    f"Content-Length: {len(body)}\r\n"
                    "Connection: close\r\n\r\n"
                ).encode() + body
                self.request.sendall(resp)
                return
            if "Content-Length:" in text:
                length = int(text.split("Content-Length:")[1].split("\r\n")[0].strip())
                header_end = text.find("\r\n\r\n")
                body = text[header_end + 4:]
                while len(body) < length:
                    body += self.request.recv(65536)
            else:
                body = text
            try:
                data = json.loads(body)
            except Exception:
                data = {}
            action = data.get("action")
            identity = data.get("identity", "default")
            payload = data.get("payload", b"")
            if isinstance(payload, str):
                payload = payload.encode("utf-8", errors="ignore")
            allowed, why = self._authorised(str(action or ""), identity)
            if not allowed:
                result = {"status": "error", "reason": "unauthorised", "detail": why}
            elif action == "enroll" and identity not in ALLOWED_IDENTITIES:
                # Enrolling anyone but the configured admin is refused outright,
                # even for root. "Enroll only me" is enforced here, not merely
                # intended.
                result = {"status": "error", "reason": "identity_not_enrollable",
                          "detail": f"allowed: {sorted(ALLOWED_IDENTITIES)}"}
            elif action == "enroll":
                result = enroll(identity, payload)
            elif action == "verify":
                result = verify(identity, payload)
            elif action == "verify_correlation":
                stored_hex = data.get("stored_hex", "")
                live_hex = data.get("live_hex", "")
                threshold = data.get("threshold", THRESHOLD)
                result = verify_correlation(stored_hex, live_hex, threshold)
            elif action == "capture":
                try:
                    result = {"status": "ok", "signature": _capture_signature()}
                except Exception as e:
                    result = {"status": "error", "reason": str(e)}
            else:
                result = {"status": "error", "reason": "unknown_action"}
            out = json.dumps(result).encode("utf-8")
            resp = (
                "HTTP/1.1 200 OK\r\n"
                "Content-Type: application/json\r\n"
                f"Content-Length: {len(out)}\r\n"
                "Connection: close\r\n\r\n"
            ).encode() + out
            self.request.sendall(resp)
        except Exception as e:
            try:
                self.request.sendall(json.dumps({"status": "error", "reason": str(e)}).encode())
            except Exception:
                pass

def serve():
    ensure_state()
    os.makedirs(os.path.dirname(SOCKET_PATH), exist_ok=True)
    if os.path.exists(SOCKET_PATH):
        os.remove(SOCKET_PATH)
    server = socketserver.UnixStreamServer(SOCKET_PATH, BDEHandler)
    # 0660 root:shield-admin. The socket is the access-control boundary for a
    # system-wide path, so it is group-restricted rather than world-reachable.
    # livings is in shield-admin, so bde-enroll/bde-verify work; anything else
    # cannot open the socket at all. Peer-uid checks above are the second gate.
    os.chmod(SOCKET_PATH, 0o660)
    try:
        import grp
        gid = grp.getgrnam(os.environ.get("BDE_SOCKET_GROUP", "shield-admin")).gr_gid
        os.chown(SOCKET_PATH, 0, gid)
    except (KeyError, PermissionError, ImportError) as exc:
        print(f"BDE daemon: could not set socket group ({exc}); left root:root 0660",
              file=sys.stderr)
    print(f"BDE daemon listening on {SOCKET_PATH}", flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        try:
            server.server_close()
            if os.path.exists(SOCKET_PATH):
                os.remove(SOCKET_PATH)
        except Exception:
            pass

if __name__ == "__main__":
    serve()
