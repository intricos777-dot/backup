#!/usr/bin/env python3
# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
"""
void-bridge — local control surface that exposes a Void Editor workspace and
its git remotes to Hermes (or any MCP client).

Dependency-free stdlib HTTP server. All state-changing calls require a Bearer
token (VOID_BRIDGE_TOKEN). Every path is confined to VOID_BRIDGE_ROOT.

Functional API (module-level b_* funcs) is reused by mcp_server.py so the MCP
layer and the HTTP layer share identical security + behaviour.

Env:
  VOID_BRIDGE_TOKEN  required
  VOID_BRIDGE_ROOT   default ~/Projects   (the Void workspace root)
  VOID_BRIDGE_HOST   default 127.0.0.1
  VOID_BRIDGE_PORT   default 8787
"""
import os
import sys
import json
import re
import subprocess
import pathlib
import hashlib
import urllib.parse
import hmac
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

ROOT = pathlib.Path(os.path.expanduser(os.environ.get("VOID_BRIDGE_ROOT", "~/Projects"))).resolve()
TOKEN = os.environ.get("VOID_BRIDGE_TOKEN")
HOST = os.environ.get("VOID_BRIDGE_HOST", "127.0.0.1")
PORT = int(os.environ.get("VOID_BRIDGE_PORT", "8787"))
MAX_BODY = 8 * 1024 * 1024  # 8 MiB — /write carries whole file bodies

if not TOKEN:
    sys.stderr.write("VOID_BRIDGE_TOKEN is required\n")
    sys.exit(1)


# --------------------------------------------------------------------------- #
# security: confine every path under ROOT                                      #
# --------------------------------------------------------------------------- #
def deny_escape(p):
    p = pathlib.Path(p)
    resolved = p.resolve() if p.is_absolute() else (ROOT / p).resolve()
    if resolved != ROOT and ROOT not in resolved.parents:
        raise PermissionError(f"{resolved} escapes {ROOT}")
    return resolved


def git(repo, *args, input=None, timeout=90):
    repo = pathlib.Path(repo)
    candidate = repo if repo.is_absolute() else (ROOT / repo)
    candidate = candidate.resolve()
    if ROOT not in candidate.parents and candidate != ROOT:
        # a bare repo name like "living-sin-models" — also confine to ROOT
        if not (ROOT / repo).exists():
            raise PermissionError(f"{repo} not under {ROOT}")
        candidate = (ROOT / repo).resolve()
    if not (candidate / ".git").is_dir():
        raise FileNotFoundError(f"{candidate} is not a git repo")
    repo = candidate
    cmd = ["git", "-C", str(repo), *args]
    return subprocess.run(cmd, capture_output=True, text=True, input=input, timeout=timeout)


# --------------------------------------------------------------------------- #
# functional API                                                               #
# --------------------------------------------------------------------------- #
def b_health():
    return {"ok": True, "root": str(ROOT)}


def b_tree(path=".", depth=2):
    base = deny_escape(pathlib.Path(path))

    def walk(p, d):
        if d > depth:
            return []
        nodes = []
        try:
            for c in sorted(p.iterdir()):
                if c.name == ".git":
                    continue
                node = {"name": c.name, "dir": c.is_dir()}
                if c.is_dir() and d < depth:
                    node["children"] = walk(c, d + 1)
                nodes.append(node)
        except PermissionError:
            pass
        return nodes

    return {"path": str(path), "nodes": walk(base, 0)}


def b_read(path):
    p = deny_escape(pathlib.Path(path))
    if not p.is_file():
        raise FileNotFoundError(f"{p} is not a file")
    data = p.read_bytes()
    if len(data) > 5_000_000:
        raise ValueError("file exceeds 5MB read cap")
    return {"path": str(p.relative_to(ROOT)), "content": data.decode(errors="replace")}


def b_search(pattern, path=".", glob="*", limit=50):
    target = deny_escape(pathlib.Path(path))
    try:
        r = subprocess.run(
            ["rg", "-n", "--hidden", "--glob", glob, "-m", str(limit), pattern, str(target)],
            capture_output=True, text=True, timeout=60,
        )
        lines = [l for l in r.stdout.splitlines() if l]
        return {"matches": lines, "count": len(lines), "engine": "ripgrep"}
    except FileNotFoundError:
        out = []
        rx = re.compile(pattern)
        for f in target.rglob(glob):
            if not f.is_file() or ".git" in f.parts:
                continue
            try:
                for i, line in enumerate(f.read_text(errors="ignore").splitlines()):
                    if rx.search(line):
                        out.append(f"{f.relative_to(ROOT)}:{i + 1}:{line}")
                        if len(out) >= limit:
                            break
            except Exception:
                pass
            if len(out) >= limit:
                break
        return {"matches": out, "count": len(out), "engine": "stdlib"}


def b_write(path, content):
    p = deny_escape(pathlib.Path(path))
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(content)
    return {"written": str(p.relative_to(ROOT)),
            "sha1": hashlib.sha1(content.encode()).hexdigest()}


def b_reset(path, mode="backup"):
    p = deny_escape(pathlib.Path(path))
    if mode == "backup":
        bak = p.with_name(p.name + ".voidbak")
        bak.write_bytes(p.read_bytes())
        return {"reset": "backup", "backup": str(bak.relative_to(ROOT))}
    if mode == "git":
        # confine the parent walk to ROOT so we never climb into the
        # home repo (/home/livings/.git) and reset the whole machine.
        candidates = [p] + [a for a in p.parents if a == ROOT or ROOT in a.parents]
        repo = next((a for a in candidates if (a / ".git").is_dir()), None)
        if not repo:
            raise FileNotFoundError("no git repo under workspace root for reset")
        r = git(str(repo), "checkout", "--", ".")
        return {"reset": "git", "repo": str(repo.relative_to(ROOT)),
                "rc": r.returncode, "out": (r.stdout + r.stderr)[:2000]}
    raise ValueError("mode must be 'backup' or 'git'")


def b_git_status(repo):
    r = git(repo, "status", "--porcelain", "-b")
    return {"repo": str(pathlib.Path(repo).expanduser().resolve().name),
            "status": r.stdout, "rc": r.returncode}


def b_git_commit(repo, message, all_files=False):
    if all_files:
        git(repo, "add", "-A")
    r = git(repo, "commit", "-m", message)
    return {"repo": str(pathlib.Path(repo).expanduser().resolve().name),
            "rc": r.returncode, "out": (r.stdout + r.stderr)[:2000]}


def b_git_push(repo):
    r = git(repo, "push")
    return {"repo": str(pathlib.Path(repo).expanduser().resolve().name),
            "rc": r.returncode, "out": (r.stdout + r.stderr)[:2000]}


def b_git_pull(repo):
    r = git(repo, "pull", "--ff-only")
    return {"repo": str(pathlib.Path(repo).expanduser().resolve().name),
            "rc": r.returncode, "out": (r.stdout + r.stderr)[:2000]}


def b_remotes():
    repos = []
    for repo in sorted(ROOT.iterdir()):
        if (repo / ".git").is_dir():
            r = subprocess.run(["git", "-C", str(repo), "remote", "-v"],
                               capture_output=True, text=True)
            ahead = subprocess.run(
                ["git", "-C", str(repo), "rev-list", "--count",
                 "@{upstream}..HEAD"], capture_output=True, text=True)
            repos.append({"repo": repo.name,
                          "remotes": r.stdout.strip(),
                          "ahead": ahead.stdout.strip() or "0"})
    return {"repos": repos}


# --------------------------------------------------------------------------- #
# HTTP layer                                                                   #
# --------------------------------------------------------------------------- #
class Handler(BaseHTTPRequestHandler):
    def log_message(self, format, *args):  # noqa: A002 (matches BaseHTTPRequestHandler)
        pass

    def _auth(self):
        # compare_digest: a short-circuit `==` leaks the token prefix by timing.
        got = self.headers.get("Authorization", "")
        return hmac.compare_digest(got, f"Bearer {TOKEN}")

    def _send(self, code, obj):
        body = json.dumps(obj).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def _body(self):
        # A declared oversize body is refused before a single byte is read, so a
        # client cannot make the bridge allocate unbounded memory.
        raw_len = self.headers.get("Content-Length", 0)
        try:
            n = int(raw_len)
        except (TypeError, ValueError):
            raise ValueError("invalid Content-Length")
        if n < 0 or n > MAX_BODY:
            raise ValueError(f"body exceeds {MAX_BODY} bytes")
        raw = self.rfile.read(n) if n else b""
        return json.loads(raw or b"{}")

    def _wrap(self, fn, *a):
        try:
            return self._send(200, fn(*a))
        except Exception as e:
            return self._send(400, {"error": f"{type(e).__name__}: {e}"})

    def do_GET(self):
        if not self._auth():
            return self._send(401, {"error": "unauthorized"})
        u = urllib.parse.urlparse(self.path)
        q = urllib.parse.parse_qs(u.query)
        if u.path == "/health":
            return self._send(200, b_health())
        if u.path == "/tree":
            return self._wrap(b_tree, q.get("path", ["."])[0], int(q.get("depth", ["2"])[0]))
        if u.path == "/read":
            return self._wrap(b_read, q.get("path", [""])[0])
        if u.path == "/remotes":
            return self._send(200, b_remotes())
        return self._send(404, {"error": "not found"})

    def do_POST(self):
        if not self._auth():
            return self._send(401, {"error": "unauthorized"})
        u = urllib.parse.urlparse(self.path)
        b = self._body()
        routes = {
            "/search": lambda: b_search(b.get("pattern", ""), b.get("path", "."),
                                        b.get("glob", "*"), int(b.get("limit", 50))),
            "/write": lambda: b_write(b["path"], b["content"]),
            "/reset": lambda: b_reset(b["path"], b.get("mode", "backup")),
            "/git/status": lambda: b_git_status(b["repo"]),
            "/git/commit": lambda: b_git_commit(b["repo"], b["message"], b.get("all", False)),
            "/git/push": lambda: b_git_push(b["repo"]),
            "/git/pull": lambda: b_git_pull(b["repo"]),
        }
        if u.path in routes:
            return self._wrap(routes[u.path])
        return self._send(404, {"error": "not found"})


def main():
    srv = ThreadingHTTPServer((HOST, PORT), Handler)
    print(f"void-bridge listening on {HOST}:{PORT}  root={ROOT}", flush=True)
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        srv.shutdown()


if __name__ == "__main__":
    main()
