#!/usr/bin/env python3
# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
"""
torch.py — Bidirectional agent handoff system.

A torch is a structured bundle that carries files + context between AI agents.
Hermes lights it, OpenCode carries it, Copilot stores it in git — and back.

Usage:
    torch create <project> <files...> [--description "desc"]
    torch pack <project> [--output <path>]
    torch unpack <archive> [--output <path>]
    torch deploy <project> <repo_path>
    torch status <project>
    torch list
    torch add-agent <project> <agent_name>
    torch add-file <project> <file>
"""

import hashlib
import json
import os
import re
import shutil
import sys
import tarfile
from datetime import datetime, timezone
from pathlib import Path

# ------------------------------------------------------------------ constants

TORCH_DIR = Path(os.environ.get("TORCH_DIR", Path.home() / ".hermes" / "torches"))
ALLOWED_FILENAME_CHARS = re.compile(r'^[a-zA-Z0-9_.\-]+$')
PROJECT_NAME_PATTERN = re.compile(r'^[a-zA-Z0-9_\-]+$')

MAX_PROJECT_LEN = 64
MAX_FILE_COUNT = 100
MAX_FILE_SIZE = 10 * 1024 * 1024  # 10MB

# ------------------------------------------------------------------ errors


class TorchError(Exception):
    """Base exception for torch operations."""
    pass


# ------------------------------------------------------------------ validation


def validate_project_name(name: str) -> str:
    """Validate project name — alphanumeric, underscore, hyphen only."""
    if not name or not PROJECT_NAME_PATTERN.match(name):
        raise ValueError(
            f"Invalid project name: {name!r}. "
            "Use only letters, numbers, underscores, and hyphens."
        )
    if len(name) > MAX_PROJECT_LEN:
        raise ValueError(
            f"Project name too long ({len(name)} chars, max {MAX_PROJECT_LEN})."
        )
    return name


def validate_filename(filename: str) -> str:
    """Validate filename — no path traversal, no shell metacharacters."""
    if not ALLOWED_FILENAME_CHARS.match(filename):
        raise ValueError(
            f"Invalid filename: {filename!r}. "
            "Use only letters, numbers, dots, underscores, and hyphens."
        )
    return filename


def validate_file_path(file_path: str, base_dir: Path | None = None) -> Path:
    """Resolve a source file, enforcing containment, type and size limits."""
    src = Path(file_path).resolve()

    if base_dir is not None:
        try:
            src.relative_to(Path(base_dir).resolve())
        except ValueError:
            raise ValueError(
                f"File path outside allowed directory: {file_path}"
            )

    if not src.exists():
        raise FileNotFoundError(f"File not found: {file_path}")

    if src.is_dir():
        raise ValueError(f"Directories not supported as torch files: {file_path}")

    if not src.is_file():
        raise ValueError(f"Not a regular file: {file_path}")

    size = src.stat().st_size
    if size > MAX_FILE_SIZE:
        raise ValueError(
            f"File too large: {file_path} ({size} bytes, max {MAX_FILE_SIZE})"
        )

    validate_filename(src.name)
    return src


_TOML_UNESCAPE_RE = re.compile(r"\\(.)")
_TOML_UNESCAPES = {'"': '"', "\\": "\\", "n": "\n", "r": "\r", "t": "\t"}


def _toml_escape(value: str) -> str:
    """Escape a string for a TOML basic (double-quoted) string."""
    out = str(value)
    out = out.replace("\\", "\\\\")
    out = out.replace('"', '\\"')
    out = out.replace("\n", "\\n")
    out = out.replace("\r", "\\r")
    out = out.replace("\t", "\\t")
    return out


def _toml_unescape(value: str) -> str:
    """Reverse _toml_escape. Single pass so '\\\\n' stays a literal backslash+n."""
    return _TOML_UNESCAPE_RE.sub(
        lambda m: _TOML_UNESCAPES.get(m.group(1), "\\" + m.group(1)), value
    )


def _safe_extract(tar: tarfile.TarFile, dest: Path) -> None:
    """
    Extract a tar archive without letting members escape `dest`.

    Rejects absolute paths, '..' traversal, and any link or device node.
    Uses the stdlib 'data' filter as well when the runtime provides it.
    """
    dest = dest.resolve()
    for member in tar.getmembers():
        name = member.name
        if name.startswith("/") or os.path.isabs(name):
            raise TorchError(f"Refusing absolute path in archive: {name!r}")
        if ".." in Path(name).parts:
            raise TorchError(f"Refusing path traversal in archive: {name!r}")
        if member.issym() or member.islnk():
            raise TorchError(f"Refusing link member in archive: {name!r}")
        if not (member.isfile() or member.isdir()):
            raise TorchError(f"Refusing special member in archive: {name!r}")
        target = (dest / name).resolve()
        try:
            target.relative_to(dest)
        except ValueError:
            raise TorchError(f"Refusing member escaping destination: {name!r}")

    if hasattr(tarfile, "data_filter"):
        tar.extractall(dest, filter="data")
    else:
        tar.extractall(dest)


# ------------------------------------------------------------------ torch class


class NeuromorphicTorch:
    """A bidirectional agent handoff bundle."""

    def __init__(self, project: str):
        self.project = validate_project_name(project)
        self.torch_dir = TORCH_DIR / self.project
        self.metadata_file = self.torch_dir / "torch.toml"
        self.handoff_file = self.torch_dir / "handoff.md"
        self.files_dir = self.torch_dir / "files"
        self._metadata: dict = {}
        self._load_metadata()

    def _load_metadata(self) -> None:
        """Load metadata from torch.toml if it exists."""
        if not self.metadata_file.exists():
            return
        for line in self.metadata_file.read_text().splitlines():
            line = line.strip()
            if "=" not in line or line.startswith("#"):
                continue
            key, val = line.split("=", 1)
            key = key.strip()
            val = val.strip()
            if key == "agents":
                # agents is a JSON array, not a quoted string. Parsing it as a
                # plain string made add_agent() fail with
                # "'str' object has no attribute 'append'".
                try:
                    parsed = json.loads(val)
                except json.JSONDecodeError:
                    parsed = []
                self._metadata[key] = parsed if isinstance(parsed, list) else []
            else:
                self._metadata[key] = _toml_unescape(val.strip('"'))

    def _save_metadata(self) -> None:
        """Save metadata to torch.toml."""
        self.torch_dir.mkdir(parents=True, exist_ok=True)
        agents = self._metadata.get("agents", [])
        if not isinstance(agents, list):
            agents = []
        lines = [
            f'torch_id = "{_toml_escape(self._metadata.get("torch_id", ""))}"',
            f'project = "{_toml_escape(self.project)}"',
            f'created_at = "{_toml_escape(self._metadata.get("created_at", ""))}"',
            f'description = "{_toml_escape(self._metadata.get("description", ""))}"',
            f'file_count = "{_toml_escape(self._metadata.get("file_count", "0"))}"',
            f'agents = {json.dumps(agents)}',
            f'direction = "{_toml_escape(self._metadata.get("direction", "outbound"))}"',
        ]
        self.metadata_file.write_text("\n".join(lines) + "\n")
        os.chmod(self.metadata_file, 0o600)

    @property
    def torch_id(self) -> str:
        return self._metadata.get("torch_id", "")

    @property
    def description(self) -> str:
        return self._metadata.get("description", "")

    @property
    def agents(self) -> list:
        agents = self._metadata.get("agents", [])
        return agents if isinstance(agents, list) else []

    @property
    def file_count(self) -> int:
        try:
            return int(self._metadata.get("file_count", "0"))
        except (TypeError, ValueError):
            return 0

    @property
    def direction(self) -> str:
        return self._metadata.get("direction", "outbound")

    def create(self, files: list[str], description: str = "") -> None:
        """Create a new torch with the given files."""
        if len(files) > MAX_FILE_COUNT:
            raise ValueError(
                f"Maximum {MAX_FILE_COUNT} files allowed, got {len(files)}"
            )

        self.torch_dir.mkdir(parents=True, exist_ok=True, mode=0o700)
        self.files_dir.mkdir(parents=True, exist_ok=True, mode=0o700)

        now = datetime.now(timezone.utc)
        hash_input = f"{self.project}:{now.isoformat()}:{len(files)}"
        self._metadata = {
            "torch_id": hashlib.sha256(hash_input.encode()).hexdigest()[:16],
            "project": self.project,
            "created_at": now.isoformat(),
            "description": description,
            "file_count": str(len(files)),
            "agents": [],
            "direction": "outbound",
        }

        for f in files:
            src = validate_file_path(f)
            dst = self.files_dir / src.name
            shutil.copy2(src, dst)
            os.chmod(dst, 0o600)

        self._save_metadata()
        self._write_handoff()

    def _write_handoff(self) -> None:
        """Write the handoff.md file."""
        content = f"""# Torch Handoff — {self.project}

## Torch ID
{self.torch_id}

## Created
{self._metadata.get("created_at", "unknown")}

## Description
{self.description}

## Files
{self.file_count} file(s)

## Agent Chain
{', '.join(self.agents) if self.agents else '(none yet)'}

## Direction
{self.direction}

## Next Steps
Continue from this torch. Add your agent name with:
    torch add-agent {self.project} <agent_name>
"""
        self.handoff_file.write_text(content)
        os.chmod(self.handoff_file, 0o600)

    def add_agent(self, agent_name: str) -> None:
        """Add an agent to the chain."""
        if not agent_name or not agent_name.strip():
            raise ValueError("Agent name must not be empty")
        name = agent_name.strip()
        if not re.match(r'^[a-zA-Z0-9_.\- ]+$', name):
            raise ValueError(f"Invalid agent name: {agent_name!r}")
        if name not in self.agents:
            self.agents.append(name)
            self._metadata["agents"] = self.agents
            self._save_metadata()
            self._write_handoff()

    def add_file(self, file_path: str) -> None:
        """Add a file to an existing torch."""
        src = validate_file_path(file_path)
        dst = self.files_dir / src.name
        shutil.copy2(src, dst)
        os.chmod(dst, 0o600)
        self._metadata["file_count"] = str(
            len(list(self.files_dir.iterdir()))
        )
        self._save_metadata()

    def set_direction(self, direction: str) -> None:
        """Set the handoff direction: 'outbound' or 'inbound'."""
        if direction not in ("outbound", "inbound"):
            raise ValueError(
                f"Invalid direction: {direction!r}. Use 'outbound' or 'inbound'."
            )
        self._metadata["direction"] = direction
        self._save_metadata()
        self._write_handoff()

    def get_status(self) -> dict:
        """Return torch status as a dict."""
        return {
            "project": self.project,
            "torch_id": self.torch_id,
            "description": self.description,
            "created_at": self._metadata.get("created_at", ""),
            "agents": self.agents,
            "file_count": self.file_count,
            "direction": self.direction,
            "files": sorted(
                [f.name for f in self.files_dir.iterdir()]
            ) if self.files_dir.exists() else [],
        }

    @classmethod
    def load(cls, project: str) -> "NeuromorphicTorch":
        """Load an existing torch."""
        torch = cls(project)
        if not torch.torch_dir.exists():
            raise FileNotFoundError(f"Torch not found: {project}")
        return torch


# ------------------------------------------------------------------ pack/unpack


def pack_torch(project: str, output_path: str | None = None) -> str:
    """Pack a torch into a tar.gz archive."""
    torch = NeuromorphicTorch.load(project)
    if output_path is None:
        output_path = str(TORCH_DIR / f"{project}.tar.gz")
    with tarfile.open(output_path, "w:gz") as tar:
        tar.add(torch.torch_dir, arcname=project)
    os.chmod(output_path, 0o600)
    return output_path


def unpack_torch(archive_path: str, output_dir: str | None = None) -> str:
    """Unpack a torch archive, refusing members that escape output_dir."""
    if output_dir is None:
        output_dir = str(TORCH_DIR)
    output = Path(output_dir)
    output.mkdir(parents=True, exist_ok=True)
    with tarfile.open(archive_path, "r:gz") as tar:
        _safe_extract(tar, output)
    return str(output)


# ------------------------------------------------------------------ deploy


def deploy_torch(project: str, repo_path: str) -> None:
    """Deploy a torch to a repository (copies files + creates session context)."""
    torch = NeuromorphicTorch.load(project)
    repo = Path(repo_path).resolve()
    if not repo.exists():
        raise FileNotFoundError(f"Repository not found: {repo_path}")
    if not repo.is_dir():
        raise ValueError(f"Not a directory: {repo_path}")

    if torch.files_dir.exists():
        for f in torch.files_dir.iterdir():
            validate_filename(f.name)
            dst = repo / f.name
            shutil.copy2(f, dst)
            os.chmod(dst, 0o600)

    status = torch.get_status()
    session_content = f"""# OpenCode Session — {project}
## Torch: {torch.torch_id}
## Started: {datetime.now(timezone.utc).isoformat()}

## Context
{torch.description}

## Files Loaded
{chr(10).join(f'- `{f}`' for f in status['files'])}

## Agent Chain
{', '.join(torch.agents) if torch.agents else '(none yet)'}

## Direction
{torch.direction}

## Next Steps
Continue from torch handoff {torch.torch_id}
"""
    session_file = repo / ".opencode_session.md"
    session_file.write_text(session_content)
    os.chmod(session_file, 0o600)


# ------------------------------------------------------------------ status/list


def get_torch_status(project: str) -> dict:
    """Get status of a torch."""
    torch = NeuromorphicTorch.load(project)
    return torch.get_status()


def list_torches() -> list[dict]:
    """List all torches."""
    if not TORCH_DIR.exists():
        return []
    result = []
    for d in sorted(TORCH_DIR.iterdir()):
        if d.is_dir():
            try:
                torch = NeuromorphicTorch.load(d.name)
                result.append(torch.get_status())
            except Exception:
                pass
    return result


# ------------------------------------------------------------------ CLI


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(1)

    command = sys.argv[1]

    try:
        if command == "create":
            if len(sys.argv) < 4:
                print(
                    "Usage: torch create <project> <file1> [file2...] "
                    "[--description 'desc']"
                )
                sys.exit(1)
            project = sys.argv[2]
            files = []
            description = ""
            i = 3
            while i < len(sys.argv):
                if sys.argv[i] == "--description" and i + 1 < len(sys.argv):
                    description = sys.argv[i + 1]
                    i += 2
                else:
                    files.append(sys.argv[i])
                    i += 1
            torch = NeuromorphicTorch(project)
            torch.create(files, description)
            print(f"Created torch: {project} (id: {torch.torch_id})")

        elif command == "pack":
            if len(sys.argv) < 3:
                print("Usage: torch pack <project> [--output <path>]")
                sys.exit(1)
            project = sys.argv[2]
            output = None
            if "--output" in sys.argv:
                idx = sys.argv.index("--output")
                if idx + 1 < len(sys.argv):
                    output = sys.argv[idx + 1]
            path = pack_torch(project, output)
            print(f"Packed torch: {path}")

        elif command == "unpack":
            if len(sys.argv) < 3:
                print("Usage: torch unpack <archive> [--output <path>]")
                sys.exit(1)
            archive = sys.argv[2]
            output = None
            if "--output" in sys.argv:
                idx = sys.argv.index("--output")
                if idx + 1 < len(sys.argv):
                    output = sys.argv[idx + 1]
            path = unpack_torch(archive, output)
            print(f"Unpacked torch to: {path}")

        elif command == "deploy":
            if len(sys.argv) < 4:
                print("Usage: torch deploy <project> <repo_path>")
                sys.exit(1)
            deploy_torch(sys.argv[2], sys.argv[3])
            print(f"Deployed torch: {sys.argv[2]} -> {sys.argv[3]}")

        elif command == "status":
            if len(sys.argv) < 3:
                print("Usage: torch status <project>")
                sys.exit(1)
            status = get_torch_status(sys.argv[2])
            print(json.dumps(status, indent=2))

        elif command == "list":
            torches = list_torches()
            if not torches:
                print("No torches found.")
            else:
                for t in torches:
                    print(
                        f"  {t['project']:30} {t['torch_id']}  "
                        f"({t['file_count']} files, {len(t['agents'])} agents)"
                    )

        elif command == "add-agent":
            if len(sys.argv) < 4:
                print("Usage: torch add-agent <project> <agent_name>")
                sys.exit(1)
            torch = NeuromorphicTorch.load(sys.argv[2])
            torch.add_agent(sys.argv[3])
            print(f"Added agent '{sys.argv[3]}' to torch: {sys.argv[2]}")

        elif command == "add-file":
            if len(sys.argv) < 4:
                print("Usage: torch add-file <project> <file>")
                sys.exit(1)
            torch = NeuromorphicTorch.load(sys.argv[2])
            torch.add_file(sys.argv[3])
            print(f"Added file to torch: {sys.argv[2]}")

        else:
            print(f"Unknown command: {command}")
            print(__doc__)
            sys.exit(1)

    except (ValueError, FileNotFoundError, TorchError) as e:
        print(f"Error: {e}")
        sys.exit(1)
    except Exception as e:
        print(f"Unexpected error: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
