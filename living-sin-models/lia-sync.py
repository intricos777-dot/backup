#!/usr/bin/env python3
# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
"""lia-sync.py — register this node's models + storage endpoint with the
Lia bridge (port 4123) so other nodes know what exists and where it can be
pulled legally. Run after save-model.sh updates MANIFEST.json."""
import json, socket, sys, os, time

BRIDGE_HOST = os.environ.get("LIA_BRIDGE_HOST", "127.0.0.1")
BRIDGE_PORT = int(os.environ.get("LIA_BRIDGE_PORT", "4123"))
HERE = os.path.dirname(os.path.abspath(__file__))


def send(msg):
    s = socket.create_connection((BRIDGE_HOST, BRIDGE_PORT), timeout=5)
    s.sendall((json.dumps(msg) + "\n").encode())
    time.sleep(0.2)
    try:
        return s.recv(4096).decode().strip()
    finally:
        s.close()


def main():
    manifest = json.load(open(os.path.join(HERE, "MANIFEST.json")))
    node = manifest.get("node", "sin-main")
    models = [
        {"name": m["name"], "blob": m.get("blob"),
         "stored_at": m.get("stored_at"), "license": m.get("license")}
        for m in manifest.get("models", [])
    ]
    msg = {
        "type": "node.register",
        "payload": {
            "node": node,
            "models": models,
            "storage": manifest.get("storage", {}).get("type"),
            "ts": int(time.time()),
        },
    }
    try:
        resp = send(msg)
        print("Lia bridge:", resp or "no response")
    except Exception as e:
        print("Lia sync failed (bridge down?):", e)
        sys.exit(1)


if __name__ == "__main__":
    main()
