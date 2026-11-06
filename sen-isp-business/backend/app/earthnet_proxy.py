#!/usr/bin/env python3
# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
"""
Earthnet Proxy Broker — bridges local traffic to simulated satellite backhaul.
In production, this would connect to real earthnet hardware via serial/UDP.
For local testing/sim, forwards traffic through the existing internet uplink.
"""
from __future__ import annotations

import os
import socket
import select
import threading
import http.server
import json
from pathlib import Path

CONFIG_PATH = os.environ.get("SEN_EDGE_CONFIG", "/etc/sen/edge-config.json")
LOG_PATH = "/var/log/earthnet-proxy.log"

def log(msg: str) -> None:
    try:
        t = Path(__file__).with_suffix("")
        with open(LOG_PATH, "a") as f:
            f.write(f"{msg}\n")
    except Exception:
        print(msg)

class TransparentProxy:
    def __init__(self, listen_port: int = 5321, upstream_port: int = 5320):
        self.listen_port = listen_port
        self.upstream_port = upstream_port
        self.running = False
        self.sock = None

    def handle_client(self, client_sock: socket.socket, addr) -> None:
        try:
            target = socket.create_connection(("127.0.0.1", self.upstream_port))
            while True:
                rlist, _, _ = select.select([client_sock, target], [], [], 2)
                data = b""
                for s in rlist:
                    chunk = s.recv(4096)
                    if not chunk:
                        return
                    data += chunk
                    if s is client_sock:
                        target.sendall(chunk)
                    else:
                        client_sock.sendall(chunk)
        except Exception as e:
            log(f"client {addr} error: {e}")
        finally:
            try:
                client_sock.close()
            except:
                pass

    def run(self) -> None:
        self.sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        self.sock.bind(("127.0.0.1", self.listen_port))
        self.sock.listen(50)
        self.running = True
        log(f"earthnet proxy listening on 127.0.0.1:{self.listen_port}")
        while self.running:
            try:
                client_sock, addr = self.sock.accept()
                t = threading.Thread(target=self.handle_client, args=(client_sock, addr), daemon=True)
                t.start()
            except Exception as e:
                if self.running:
                    log(f"accept error: {e}")

    def stop(self) -> None:
        self.running = False
        if self.sock:
            self.sock.close()

class StatusHandler(http.server.BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path == "/status":
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            status = {"bound": True, "port": 5321, "upstream": 5320}
            self.wfile.write(json.dumps(status).encode())
        else:
            self.send_response(404)
            self.end_headers()

def main():
    import sys
    port = 5321
    for i, arg in enumerate(sys.argv):
        if arg == "--port" and i + 1 < len(sys.argv):
            port = int(sys.argv[i + 1])
    proxy = TransparentProxy(listen_port=port)
    t = threading.Thread(target=proxy.run, daemon=True)
    t.start()
    server = http.server.HTTPServer(("127.0.0.1", port + 1), StatusHandler)
    log(f"earthnet broker ready on 127.0.0.1:{port} (proxy on 127.0.0.1:{port-1})")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        proxy.stop()
        server.shutdown()

if __name__ == "__main__":
    main()