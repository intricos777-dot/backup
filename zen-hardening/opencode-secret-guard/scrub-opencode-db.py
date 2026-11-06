#!/usr/bin/env python3
# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
#
# scrub-opencode-db.py — remove leaked secret values/fragments from the
# opencode session database, WAL, and text caches. Dry-run by default.
#
# Typical use (run after quitting opencode):
#   ./scrub-opencode-db.py --from-kwallet github_pat_intricos777-dot --prefixes 11 --apply
#   ./scrub-opencode-db.py --needle-file ~/.config/secret-watch/leaked-values.txt --apply
#   ./scrub-opencode-db.py --scan-patterns --apply
#
# It never prints a secret value. Counts only.

import argparse
import os
import re
import sqlite3
import subprocess
import sys
import tempfile
from pathlib import Path

DEFAULT_DB = Path.home() / ".local/share/opencode/opencode.db"
DEFAULT_DIRS = [
    Path.home() / ".local/share/opencode",
    Path.home() / ".local/state/opencode",
]

SCAN_PATTERNS = [
    re.compile(r"github_pat_[A-Za-z0-9_]{22,255}"),
    re.compile(r"gh[pousr]_[A-Za-z0-9]{36,}"),
    re.compile(r"sk-ant-[A-Za-z0-9_-]{20,}"),
    re.compile(r"sk-(?:proj-)?[A-Za-z0-9_-]{20,}"),
    re.compile(r"xox[baprs]-[A-Za-z0-9-]{10,}"),
    re.compile(r"(?:AKIA|ASIA)[0-9A-Z]{16}"),
    re.compile(r"AIza[0-9A-Za-z_-]{35}"),
    re.compile(r"-----BEGIN [A-Z0-9 ]*PRIVATE KEY-----[\s\S]{0,20000}?-----END [A-Z0-9 ]*PRIVATE KEY-----"),
]

SKIP_DIRS = {".git", "node_modules", "__pycache__", ".cache", "venv", ".venv"}
SKIP_SUFFIXES = (".db", ".db-wal", ".db-shm", ".db-journal", ".pyc", ".so")
MAX_FILE_BYTES = 20_000_000


def kwallet_read(entry: str, folder: str, wallet: str, app: str) -> str:
    try:
        import dbus
    except Exception as exc:
        raise SystemExit(f"dbus-python unavailable: {exc}")
    bus = dbus.SessionBus()
    obj = bus.get_object("org.kde.kwalletd6", "/modules/kwalletd6")
    kw = dbus.Interface(obj, "org.kde.KWallet")
    handle = int(kw.open(wallet, dbus.Int64(0), app))
    if handle < 0:
        raise SystemExit("could not open KWallet")
    try:
        value = str(kw.readPassword(handle, folder, entry, app))
    finally:
        try:
            kw.close(handle, False, app)
        except Exception:
            pass
    if not value:
        raise SystemExit("KWallet entry is empty or missing")
    return value.strip()


def derive_needles(values, prefixes, minimum=8):
    needles = set()
    for value in values:
        value = value.strip()
        if len(value) >= minimum:
            needles.add(value)
        for n in prefixes:
            if n < minimum:
                raise SystemExit(f"prefix length {n} is below the minimum of {minimum}")
            if len(value) >= n:
                needles.add(value[:n])
    return sorted(needles, key=len, reverse=True)


def scrub_text(text, needles, scan_patterns):
    count = 0
    for needle in needles:
        if needle in text:
            count += text.count(needle)
            text = text.replace(needle, "[REDACTED]")
    if scan_patterns:
        for rx in SCAN_PATTERNS:
            def repl(_m):
                nonlocal count
                count += 1
                return "[REDACTED]"
            text = rx.sub(repl, text)
    return text, count


def identifier(name: str) -> str:
    return '"' + name.replace('"', '""') + '"'


def table_columns(conn, table):
    rows = conn.execute(f"PRAGMA table_info({identifier(table)})").fetchall()
    return [(r[1], (r[2] or "").upper(), int(r[5])) for r in rows]


def text_column(kind: str) -> bool:
    return kind == "" or any(token in kind for token in ("TEXT", "CHAR", "CLOB"))


def scrub_table(conn, table, needles, scan_patterns, apply):
    columns = table_columns(conn, table)
    cols = [c for c in columns if text_column(c[1])]
    if not cols:
        return 0, 0
    pk = [c[0] for c in columns if c[2] > 0]
    use_rowid = not pk
    select_cols = ", ".join(identifier(c[0]) for c in cols)
    if use_rowid:
        select_sql = f"SELECT rowid, {select_cols} FROM {identifier(table)}"
        where = "rowid = ?"
        keys = [None]
    else:
        keys = pk
        pk_sql = ", ".join(identifier(k) for k in keys)
        select_sql = f"SELECT {pk_sql}, {select_cols} FROM {identifier(table)}"
        where = " AND ".join(f"{identifier(k)} = ?" for k in keys)
    try:
        rows = conn.execute(select_sql).fetchall()
    except sqlite3.Error:
        return 0, 0
    changed_cells = 0
    changed_rows = 0
    for row in rows:
        key_values = list(row[: len(keys)]) if not use_rowid else [row[0]]
        values = list(row[len(keys) :])
        updates = []
        for col, value in zip(cols, values):
            if not isinstance(value, str) or not value:
                continue
            new_value, count = scrub_text(value, needles, scan_patterns)
            if count:
                updates.append((col[0], new_value, count))
        if not updates:
            continue
        changed_rows += 1
        changed_cells += sum(u[2] for u in updates)
        if apply:
            for col_name, new_value, _count in updates:
                conn.execute(
                    f"UPDATE {identifier(table)} SET {identifier(col_name)} = ? WHERE {where}",
                    (new_value, *key_values),
                )
    return changed_rows, changed_cells


def db_scan(db: Path, needles, scan_patterns, apply: bool):
    if not db.is_file():
        return 0, 0
    uri = f"file:{db}?mode={'rw' if apply else 'ro'}"
    conn = sqlite3.connect(uri, uri=True, timeout=10)
    try:
        conn.execute("PRAGMA busy_timeout=5000")
        if apply:
            conn.execute("PRAGMA secure_delete=ON")
            try:
                conn.execute("PRAGMA wal_checkpoint(TRUNCATE)")
            except sqlite3.Error:
                pass
        tables = [
            r[0]
            for r in conn.execute(
                "SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%'"
            ).fetchall()
        ]
        total_rows = 0
        total_cells = 0
        for table in tables:
            rows, cells = scrub_table(conn, table, needles, scan_patterns, apply)
            total_rows += rows
            total_cells += cells
        if apply:
            conn.commit()
            try:
                conn.execute("PRAGMA wal_checkpoint(TRUNCATE)")
            except sqlite3.Error:
                pass
            try:
                conn.execute("VACUUM")
            except sqlite3.Error as exc:
                print(f"warning: VACUUM failed: {exc}", file=sys.stderr)
        return total_rows, total_cells
    finally:
        conn.close()


def scrub_file(path: Path, needles, scan_patterns, apply: bool):
    try:
        if path.is_symlink() or not path.is_file():
            return 0, 0
        if path.name.endswith(SKIP_SUFFIXES) or path.stat().st_size > MAX_FILE_BYTES:
            return 0, 0
        data = path.read_bytes()
        if b"\x00" in data[:4096]:
            return 0, 0
        text = data.decode("utf-8", "ignore")
        new_text, count = scrub_text(text, needles, scan_patterns)
        if count and apply:
            fd, tmp_name = tempfile.mkstemp(prefix=".scrub-", dir=str(path.parent))
            try:
                with os.fdopen(fd, "w", encoding="utf-8") as fh:
                    fh.write(new_text)
                os.chmod(tmp_name, path.stat().st_mode & 0o777)
                os.replace(tmp_name, path)
            finally:
                if os.path.exists(tmp_name):
                    os.unlink(tmp_name)
        return (1 if count else 0), count
    except OSError:
        return 0, 0


def walk_files(dirs):
    for root in dirs:
        if not root.is_dir():
            continue
        for dirpath, dirnames, filenames in os.walk(root):
            dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS]
            for name in filenames:
                yield Path(dirpath) / name


def opencode_running() -> bool:
    try:
        result = subprocess.run(["pgrep", "-x", "opencode"], capture_output=True, text=True)
        return result.returncode == 0
    except OSError:
        return False


def main() -> int:
    parser = argparse.ArgumentParser(description="Scrub leaked secrets from opencode state.")
    parser.add_argument("--db", type=Path, default=DEFAULT_DB)
    parser.add_argument("--dir", dest="dirs", type=Path, action="append", help="extra state dir to scrub")
    parser.add_argument("--from-kwallet", metavar="ENTRY", help="read the source value from KWallet")
    parser.add_argument("--kwallet-folder", default="tokens")
    parser.add_argument("--kwallet-wallet", default="kdewallet")
    parser.add_argument("--kwallet-app", default="opencode", help="KWallet application id used for access")
    parser.add_argument("--needle-file", type=Path, help="file with leaked values/fragments, one per line")
    parser.add_argument("--prefixes", default="", help="comma-separated prefix lengths to derive, e.g. 8,11,16")
    parser.add_argument("--scan-patterns", action="store_true", help="also find/redact full credential patterns")
    parser.add_argument("--apply", action="store_true", help="write changes (default: dry-run)")
    parser.add_argument("--force", action="store_true", help="run even if opencode is running (unsafe)")
    args = parser.parse_args()

    values = []
    if args.from_kwallet:
        values.append(kwallet_read(args.from_kwallet, args.kwallet_folder, args.kwallet_wallet, args.kwallet_app))
    if args.needle_file:
        if not args.needle_file.is_file():
            raise SystemExit(f"needle file not found: {args.needle_file}")
        for line in args.needle_file.read_text(encoding="utf-8", errors="ignore").splitlines():
            line = line.strip()
            if line and not line.startswith("#"):
                values.append(line)
    prefixes = [int(x) for x in args.prefixes.split(",") if x.strip()] if args.prefixes else []
    needles = derive_needles(values, prefixes)
    if not needles and not args.scan_patterns:
        raise SystemExit("no needles: use --from-kwallet, --needle-file, or --scan-patterns")

    if args.apply and opencode_running() and not args.force:
        raise SystemExit("opencode is running; quit it first (or pass --force, which may be overwritten)")

    dirs = [args.db.parent] + (args.dirs or DEFAULT_DIRS)
    seen_dirs = []
    for d in dirs:
        if d not in seen_dirs:
            seen_dirs.append(d)

    print(f"needles: {len(needles)} (lengths {sorted({len(n) for n in needles})})")
    print(f"patterns: {'on' if args.scan_patterns else 'off'}")
    print(f"mode: {'APPLY' if args.apply else 'DRY-RUN'}")

    rows, cells = db_scan(args.db, needles, args.scan_patterns, args.apply)
    print(f"database: {rows} row(s), {cells} value(s) matched")

    files = 0
    file_hits = 0
    for path in walk_files(seen_dirs):
        f, c = scrub_file(path, needles, args.scan_patterns, args.apply)
        files += f
        file_hits += c
    print(f"files: {files} file(s), {file_hits} match(es)")

    if args.apply:
        rows2, cells2 = db_scan(args.db, needles, args.scan_patterns, False)
        files2 = 0
        hits2 = 0
        for path in walk_files(seen_dirs):
            f, c = scrub_file(path, needles, args.scan_patterns, False)
            files2 += f
            hits2 += c
        print(f"remaining after apply: database {cells2} value(s), files {hits2} match(es)")
        if cells2 or hits2:
            print("warning: residual matches remain; rerun after quitting opencode", file=sys.stderr)
            return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
