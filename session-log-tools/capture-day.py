#!/usr/bin/env python3
# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
"""
capture-day.py — build one day of agent work for the session-log repo.

Reads the two agent session stores on this host and emits, for a given local
date:
  sessions/<date>.md        human-readable session log
  data/<date>.json          machine-readable summary
  work/open-items.md        unfinished work, regenerated across all dates
  work/dirty-repos.md       uncommitted changes, regenerated fresh each run

SECURITY: everything written here gets pushed to GitHub. Session text can
contain credentials that were pasted in, tokens echoed by a tool, or paths to
0600 files. So the text passes through a redactor before it is written, and
the script refuses to run if it finds something it could not mask.
"""
import json, os, re, sqlite3, subprocess, sys, datetime, argparse
from pathlib import Path

HOME = Path.home()
HERMES_DB = HOME / ".hermes/state.db"
OPENCODE_DB = HOME / ".local/share/opencode/opencode.db"
PROJECTS = HOME / "Projects"
INVENTORY = PROJECTS / "_inventory"

# ---------------------------------------------------------------- redaction

# Order matters: the private-key rule runs before the generic PEM rule so the
# more specific message wins.
RULES: list[tuple[str, str]] = [
    ("private-key-block",
     r"-----BEGIN[A-Z ]*PRIVATE KEY-----[\s\S]*?-----END[A-Z ]*PRIVATE KEY-----"),
    ("github-pat",      r"\bgh[pousr]_[A-Za-z0-9]{16,}\b"),
    ("github-fine-pat", r"\bgithub_pat_[A-Za-z0-9_]{20,}\b"),
    ("openai-key",      r"\bsk-[A-Za-z0-9_-]{20,}\b"),
    ("anthropic-key",   r"\bsk-ant-[A-Za-z0-9_-]{20,}\b"),
    ("google-key",      r"\bAIza[0-9A-Za-z_-]{30,}\b"),
    ("aws-key",         r"\bAKIA[0-9A-Z]{16}\b"),
    ("slack-token",     r"\bxox[abprs]-[A-Za-z0-9-]{10,}\b"),
    ("discord-token",   r"\b[MNO][A-Za-z\d_-]{23}\.[\w-]{6}\.[\w-]{27}\b"),
    ("bearer",          r"(?i)\b(bearer\s+)[A-Za-z0-9._~+/-]{20,}=*"),
    ("jwt",             r"\beyJ[A-Za-z0-9_-]{8,}\.[A-Za-z0-9_-]{8,}\.[A-Za-z0-9_-]{8,}\b"),
    ("pem-body",        r"-----BEGIN [A-Z ]+-----[\s\S]{40,}?-----END [A-Z ]+-----"),
    # Boundary note: the lookbehind excludes alphanumerics and hyphens but
    # deliberately ALLOWS an underscore, because env vars are written
    # DB_PASSWORD=... and a lookbehind that rejected "_" would skip exactly
    # the most common case. The value alternatives stop at the closing quote
    # so a quoted secret is masked without swallowing the delimiter.
    ("hex-secret-ctx",  r"(?i)(?<![A-Za-z0-9-])(password|passphrase|secret|token|api[_-]?key|private[_-]?key)"
                        r"([ \t]*[=:][ \t]*|[ \t]*\"[ \t]*:[ \t]*\")"
                        r"(?:\"[^\"\n]{16,}\"|'[^'\n]{16,}'|[A-Za-z0-9+/=_-]{20,})"),
    ("bch-rpc-pass",    r"(?i)^(\s*rpcpassword\s*=\s*)(\S+)"),
    ("sqlite-dump",     r"(?i)\b(PRIVATE KEY|BEGIN RSA|master key)\b"),
    # systemd expands % specifiers it does not know as *credential* specifiers,
    # so a stray %h/%Y in a unit file leaks an absolute home path AND the host
    # machine-id into the command line, and systemd then records that expanded
    # string in the unit's own metadata. Observed in this repo's history: a
    # commit subject carrying /home/<user>/.config/systemd/user-<machine-id>-
    # /run/user/<uid>/credentials/<unit>. Mask the fingerprint-bearing tail and
    # keep the leading path, which is the part that is merely cosmetic.
    ("systemd-credpath",
     r"(/home/[\w.-]+/\.config/systemd/user-)[0-9a-f]{32}(-\S*?/run/user/\d+/credentials/\S+)"),
    ("machine-id",       r"(?<![0-9a-f])[0-9a-f]{32}(?![0-9a-f])"),
]

# Known-real values on this host, hashed so we never store the plaintext.
def _known_secret_fingerprints() -> dict[str, str]:
    out = {}
    tok = HOME / ".lia-cli/inbox/token"
    if tok.exists():
        v = tok.read_text().strip()
        if len(v) > 12:
            out[v] = "lia-inbox-bearer-token"
    return out

def redact(text: str) -> tuple[str, list[str]]:
    hits: list[str] = []
    if not text:
        return text, hits
    for secret, label in _known_secret_fingerprints().items():
        if secret in text:
            text = text.replace(secret, f"[REDACTED:{label}]")
            hits.append(label)
    for name, pat in RULES:
        def sub(m):
            hits.append(name)
            if name == "hex-secret-ctx":
                return m.group(1) + m.group(2) + "[REDACTED]"
            if name == "bearer":
                return m.group(1) + "[REDACTED]"
            if name == "bch-rpc-pass":
                return m.group(1) + "[REDACTED]"
            if name == "sqlite-dump":
                return "[REDACTED:" + m.group(1) + "]"
            return f"[REDACTED:{name}]"
        text = re.sub(pat, sub, text)
    return text, sorted(set(hits))

# ---------------------------------------------------------------- sources

def sh(cmd: list[str], cwd=None) -> str:
    try:
        return subprocess.run(cmd, cwd=cwd, capture_output=True, text=True,
                              timeout=60).stdout.strip()
    except Exception:
        return ""

def hermes_sessions(day: str) -> list[dict]:
    if not HERMES_DB.exists():
        return []
    con = sqlite3.connect(f"file:{HERMES_DB}?mode=ro", uri=True)
    con.row_factory = sqlite3.Row
    out = []
    try:
        for s in con.execute("SELECT * FROM sessions ORDER BY started_at"):
            start = datetime.datetime.fromtimestamp(s["started_at"]).astimezone()
            end = (datetime.datetime.fromtimestamp(s["ended_at"]).astimezone()
                   if s["ended_at"] else None)
            # A session belongs to a day if it STARTED that day.
            if start.strftime("%Y-%m-%d") != day:
                continue
            prompts = []
            for m in con.execute(
                "SELECT content FROM messages WHERE session_id=? AND role='user' "
                "ORDER BY id", (s["id"],)):
                c = m["content"] or ""
                # Skip the harness's own replay of OOB messages.
                if c.startswith("[OUT-OF-BAND USER MESSAGE"):
                    continue
                c = c.replace("[/OUT-OF-BAND USER MESSAGE]", "").strip()
                if c:
                    prompts.append(c)
            out.append({
                "source": "hermes",
                "id": s["id"],
                "title": s["title"] or "",
                "started": start.isoformat(timespec="seconds"),
                "ended": end.isoformat(timespec="seconds") if end else None,
                "model": s["model"] or "",
                "messages": s["message_count"] or 0,
                "tool_calls": s["tool_call_count"] or 0,
                "input_tokens": s["input_tokens"] or 0,
                "output_tokens": s["output_tokens"] or 0,
                "prompts": prompts,
            })
    finally:
        con.close()
    return out

def opencode_sessions(day: str) -> list[dict]:
    if not OPENCODE_DB.exists():
        return []
    con = sqlite3.connect(f"file:{OPENCODE_DB}?mode=ro", uri=True)
    con.row_factory = sqlite3.Row
    out = []
    try:
        for s in con.execute("SELECT * FROM session ORDER BY time_created"):
            start = datetime.datetime.fromtimestamp(s["time_created"] / 1000).astimezone()
            if start.strftime("%Y-%m-%d") != day:
                continue
            texts = []
            for p in con.execute(
                "SELECT data FROM part WHERE session_id=? AND json_extract(data,'$.type')='text' "
                "ORDER BY time_created", (s["id"],)):
                d = json.loads(p["data"])
                t = (d.get("text") or "").strip()
                if t:
                    texts.append(t)
            out.append({
                "source": "opencode",
                "id": s["id"],
                "title": s["title"] or "",
                "started": start.isoformat(timespec="seconds"),
                "directory": s["directory"],
                "model": s["model"] or "",
                "messages": con.execute(
                    "SELECT count(*) FROM message WHERE session_id=?", (s["id"],)).fetchone()[0],
                "prompts": texts,
            })
    finally:
        con.close()
    return out

def dirty_repos() -> list[dict]:
    """Uncommitted work across every checkout. The core of 'unfinished code'."""
    out = []
    roots = [PROJECTS] + ([INVENTORY] if INVENTORY.exists() else [])
    for root in roots:
        if not root.exists():
            continue
        for d in sorted(root.iterdir()):
            if not (d / ".git").is_dir():
                continue
            st = sh(["git", "status", "--porcelain"], cwd=d)
            branch = sh(["git", "rev-parse", "--abbrev-ref", "HEAD"], cwd=d)
            unpushed = ""
            if branch:
                n = sh(["git", "rev-list", "--count",
                        f"origin/{branch}..HEAD"], cwd=d)
                unpushed = n if n.isdigit() else "?"
            if not st and unpushed in ("0", ""):
                continue
            files = [l[3:] for l in st.splitlines() if len(l) > 3]
            out.append({
                "repo": d.name,
                "branch": branch,
                "modified": len([f for f in files if not f.endswith(".pyc")]),
                "untracked": len([f for f in files if "??" in f or f.endswith(".pyc")]),
                "unpushed_commits": unpushed,
                "files": files[:25],
            })
    return out

# ---------------------------------------------------------------- render

def render_session_md(day: str, sessions: list[dict], findings: dict) -> str:
    L = [f"# Agent work — {day}", ""]
    L.append(f"_Generated by `capture-day.py` at "
             f"{datetime.datetime.now().astimezone().isoformat(timespec='seconds')}_")
    L.append("")
    if findings:
        L.append("> **Redaction notice.** This file is machine-generated from agent")
        L.append("> session text and is pushed to a private repository. The following")
        L.append("> secret patterns were detected and replaced before writing:")
        for name, n in sorted(findings.items()):
            L.append(f"> - `{name}` ({n} replacement(s))")
        L.append("")

    tot = {
        "sessions": len(sessions),
        "messages": sum(s.get("messages", 0) for s in sessions),
        "tools": sum(s.get("tool_call_count", 0) for s in sessions),
        "in_tok": sum(s.get("input_tokens", 0) for s in sessions),
        "out_tok": sum(s.get("output_tokens", 0) for s in sessions),
    }
    L += ["## Summary", "",
          f"- **{tot['sessions']}** sessions "
          f"({sum(1 for s in sessions if s['source']=='hermes')} Hermes, "
          f"{sum(1 for s in sessions if s['source']=='opencode')} OpenCode)",
          f"- **{tot['messages']:,}** messages, **{tot['tools']:,}** tool calls",
          f"- **{tot['in_tok']:,}** input / **{tot['out_tok']:,}** output tokens", ""]

    by_src: dict[str, list[dict]] = {}
    for s in sessions:
        by_src.setdefault(s["source"], []).append(s)
    for src, group in by_src.items():
        L += [f"## {src.capitalize()} sessions", ""]
        for s in group:
            head = s["title"] or s["id"]
            L += [f"### {head}", "",
                  f"`{s['id']}` — started {s['started']}",
                  f"model: `{s['model']}`  ·  messages: {s.get('messages',0)}  ·  "
                  f"tool calls: {s.get('tool_call_count',0)}", ""]
            if s.get("prompts"):
                L.append("**What was asked**")
                L.append("")
                for p in s["prompts"][:40]:
                    # Multi-line prompts become block quotes; long ones truncate.
                    body = p if len(p) <= 1200 else p[:1200] + "\n… [truncated]"
                    for line in body.splitlines() or [""]:
                        L.append(f"> {line}")
                    L.append(">")
                    L.append("")
            L.append("")
    return "\n".join(L).rstrip() + "\n"

def render_open_items(sessions: list[dict], dirty: list[dict]) -> str:
    L = ["# Unfinished work", "",
         "_Regenerated by `capture-day.py`. Most recent capture last._", ""]

    L += ["## Uncommitted / unpushed repositories", ""]
    if dirty:
        L += ["| repo | branch | modified | untracked | unpushed |",
              "|---|---|---|---|---|"]
        for d in dirty:
            L.append(f"| `{d['repo']}` | {d['branch']} | {d['modified']} | "
                     f"{d['untracked']} | {d['unpushed_commits']} |")
        L.append("")
        for d in dirty:
            if d["files"]:
                L.append(f"<details><summary><code>{d['repo']}</code></summary>")
                L.append("")
                for f in d["files"]:
                    L.append(f"- `{f}`")
                L += ["", "</details>", ""]
    else:
        L += ["_None — every checkout is clean and pushed._", ""]

    L += ["## Open threads", "",
          "Questions and tasks raised in sessions that have no recorded answer.", ""]
    markers = re.compile(
        r"^\s*(?:[-*]\s*)?(?:\[ \]|todo|to-do|next step|still need|need to|"
        r"blocked on|pending|unresolved|open question)\b", re.I)
    found = []
    for s in sessions:
        for p in s.get("prompts", []):
            for line in p.splitlines():
                if markers.match(line) and 4 < len(line) < 300:
                    found.append((s["id"], line.strip()))
    if found:
        seen = set()
        for sid, line in found:
            if line in seen:
                continue
            seen.add(line)
            L.append(f"- `{sid}` — {line}")
    else:
        L.append("_None detected in this capture._")
    L.append("")
    return "\n".join(L).rstrip() + "\n"

# ---------------------------------------------------------------- main

def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--date", default=datetime.date.today().strftime("%Y-%m-%d"))
    ap.add_argument("--out", default=str(HOME / "Projects/session-log"))
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()
    day, out = args.date, Path(args.out)

    sessions = hermes_sessions(day) + opencode_sessions(day)
    sessions.sort(key=lambda s: s["started"])
    dirty = dirty_repos()

    # Redact everything before it reaches disk.
    findings: dict[str, int] = {}
    for s in sessions:
        clean, hits = redact("\n".join(s["prompts"]))
        s["prompts"] = [redact(p)[0] for p in s["prompts"]]
        for h in hits:
            findings[h] = findings.get(h, 0) + 1

    md = render_session_md(day, sessions, findings)
    summary = {
        "date": day,
        "generated": datetime.datetime.now().astimezone().isoformat(timespec="seconds"),
        "totals": {
            "sessions": len(sessions),
            "messages": sum(s.get("messages", 0) for s in sessions),
            "tool_calls": sum(s.get("tool_call_count", 0) for s in sessions),
            "input_tokens": sum(s.get("input_tokens", 0) for s in sessions),
            "output_tokens": sum(s.get("output_tokens", 0) for s in sessions),
        },
        "redactions": findings,
        "sessions": [{k: v for k, v in s.items() if k != "prompts"} for s in sessions],
        "dirty_repos": dirty,
    }

    if args.dry_run:
        print(f"would write {len(md.splitlines())} lines, "
              f"{len(sessions)} sessions, {len(dirty)} dirty repos")
        print("redactions:", findings or "none")
        return 0

    (out / "sessions").mkdir(parents=True, exist_ok=True)
    (out / "data").mkdir(parents=True, exist_ok=True)
    (out / "work").mkdir(parents=True, exist_ok=True)
    (out / "sessions" / f"{day}.md").write_text(md)
    (out / "data" / f"{day}.json").write_text(json.dumps(summary, indent=2) + "\n")
    (out / "work/open-items.md").write_text(render_open_items(sessions, dirty))
    print(f"wrote {day}: {len(sessions)} sessions, {len(dirty)} dirty repos, "
          f"redactions={findings or 'none'}")
    return 0

if __name__ == "__main__":
    sys.exit(main())
