# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
"""Local-only persistent harness-state helpers.

Vendored from PrimeIntellect-ai/prime-agent, MIT License, with all network,
auth, token, and host-request code removed. State is stored as local JSON
under a Lia-controlled directory.
"""
from __future__ import annotations

import json
import os
from dataclasses import asdict, dataclass, field, fields
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Literal

HarnessKind = Literal["prompt", "memory", "skill", "subagent"]
HarnessScope = Literal["local", "global"]

_DEFAULT_FILE_NAME = "harness_state.json"
_DEFAULT_HARNESS_DIR_NAME = "harness"
_KINDS: tuple[HarnessKind, ...] = ("prompt", "memory", "skill", "subagent")
_state_cache: dict[tuple[Path, HarnessScope], "HarnessState"] = {}


def _now() -> str:
    return datetime.now(timezone.utc).isoformat()


def _slug(raw: str, fallback: str) -> str:
    normalized = "".join(ch.lower() if ch.isalnum() else "_" for ch in raw.strip())
    normalized = "_".join(part for part in normalized.split("_") if part)
    return (normalized or fallback)[:80]


def _lia_harness_dir() -> Path:
    # Always local to Lia's project data. No Prime Agent paths.
    root = os.environ.get("LIA_HARNESS_STATE_DIR")
    if root:
        return Path(root).expanduser().resolve()
    return Path(__file__).resolve().parent.parent / "data" / "harness"


def _state_file(state_dir: str | Path | None = None, *, global_: bool = False) -> Path:
    root: str | Path | None = state_dir
    if root is None:
        root = _lia_harness_dir()
    return Path(root).expanduser().resolve() / _DEFAULT_FILE_NAME


@dataclass
class HarnessEntry:
    id: str
    kind: HarnessKind
    title: str
    content: str
    path: str = "general"
    scope: HarnessScope = "local"
    reference: dict[str, Any] = field(default_factory=dict)
    arguments: dict[str, Any] = field(default_factory=dict)
    metadata: dict[str, Any] = field(default_factory=dict)
    source: str = "agent"
    created_at: str = field(default_factory=_now)
    updated_at: str = field(default_factory=_now)
    version: int = 1


@dataclass
class RefinementEvent:
    id: str
    trigger: str
    changes: list[str]
    evidence: str = ""
    outcome: str = ""
    created_at: str = field(default_factory=_now)


_ENTRY_FIELDS = {field.name for field in fields(HarnessEntry)}
_REFINEMENT_FIELDS = {field.name for field in fields(RefinementEvent)}


def _validate_python_skill_reference(reference: dict[str, Any] | None) -> dict[str, Any]:
    if not isinstance(reference, dict):
        raise ValueError("skill entries require a Python reference")
    normalized = dict(reference)
    if normalized.get("type") != "python":
        raise ValueError("skill reference.type must be 'python'")
    if not any(isinstance(normalized.get(key), str) and normalized[key] for key in ("import", "python_import")):
        raise ValueError("skill reference requires a Python import")
    if not any(isinstance(normalized.get(key), str) and normalized[key] for key in ("callable", "call_pattern")):
        raise ValueError("skill reference requires a callable or call_pattern")
    return normalized


class HarnessState:
    """CRUD store for reset-free harness refinement state.

    All state is persisted to a local JSON file. No network, auth, or
    host-request bridges are used.
    """

    def __init__(
        self,
        file_path: str | Path | None = None,
        *,
        in_memory: bool = False,
        scope: HarnessScope = "local",
        local_write_error: str | None = None,
    ) -> None:
        if in_memory:
            self.file_path: Path | None = None
        else:
            self.file_path = (
                Path(file_path).expanduser().resolve()
                if file_path
                else _state_file(global_=(scope == "global"))
            )
        self.scope: HarnessScope = scope
        self._local_write_error = local_write_error
        self.entries: dict[HarnessKind, dict[str, HarnessEntry]] = {kind: {} for kind in _KINDS}
        self.refinements: list[RefinementEvent] = []
        self._loaded_mtime: int | None = None
        self.load()

    def _ensure_local_writable(self) -> None:
        if self._local_write_error is not None:
            raise RuntimeError(self._local_write_error)

    def _disk_mtime(self) -> int | None:
        if self.file_path is None:
            return None
        try:
            return self.file_path.stat().st_mtime_ns
        except OSError:
            return None

    def _sync_from_disk(self) -> None:
        if self._disk_mtime() != self._loaded_mtime:
            self.load()

    def load(self) -> "HarnessState":
        if self.file_path is None or not self.file_path.exists():
            self._loaded_mtime = None
            return self
        mtime = self._disk_mtime()
        try:
            with self.file_path.open("r", encoding="utf-8") as f:
                data = json.load(f)
        except (OSError, ValueError):
            self._loaded_mtime = None
            return self
        if not isinstance(data, dict):
            data = {}

        entries: dict[HarnessKind, dict[str, HarnessEntry]] = {kind: {} for kind in _KINDS}
        raw_entries = data.get("entries", {})
        if isinstance(raw_entries, dict):
            for kind in _KINDS:
                raw_kind_entries = raw_entries.get(kind, {})
                if isinstance(raw_kind_entries, dict):
                    for key, value in raw_kind_entries.items():
                        if not isinstance(value, dict):
                            continue
                        try:
                            entries[kind][str(key)] = HarnessEntry(**value)
                        except TypeError:
                            pass

        refinements: list[RefinementEvent] = []
        raw_refinements = data.get("refinements", [])
        if isinstance(raw_refinements, list):
            for value in raw_refinements:
                if not isinstance(value, dict):
                    continue
                try:
                    refinements.append(RefinementEvent(**value))
                except TypeError:
                    pass

        self.entries = entries
        self.refinements = refinements
        self._loaded_mtime = mtime
        return self

    def save(self) -> None:
        self._ensure_local_writable()
        if self.file_path is None:
            return
        self._sync_from_disk()
        self.file_path.parent.mkdir(parents=True, exist_ok=True)
        payload = {
            "entries": {
                kind: {key: asdict(entry) for key, entry in kind_entries.items()}
                for kind, kind_entries in self.entries.items()
                if kind_entries
            },
            "refinements": [asdict(r) for r in self.refinements],
        }
        tmp = self.file_path.with_suffix(".tmp")
        tmp.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
        tmp.replace(self.file_path)
        self._loaded_mtime = self._disk_mtime()

    # -- basic CRUD ----------------------------------------------------------

    def get(self, kind: HarnessKind | None, id: str | None, *, global_: bool = False, **kwargs: Any) -> HarnessEntry | None:
        if kwargs:
            unexpected = next(iter(kwargs))
            raise TypeError(f"unexpected keyword argument {unexpected!r}")
        scope = _resolve_global_flag(global_)
        if kind is None:
            for kind_entries in self.entries.values():
                if id in kind_entries:
                    return kind_entries[id]
            return None
        entries = self.entries.get(kind, {})
        if scope and id and id.startswith("global:"):
            id = id[7:]
        return entries.get(id)

    def list(self, kind: HarnessKind | None = None, *, global_: bool = False, **kwargs: Any) -> list[HarnessEntry]:
        if kwargs:
            unexpected = next(iter(kwargs))
            raise TypeError(f"unexpected keyword argument {unexpected!r}")
        scope = _resolve_global_flag(global_)
        out: list[HarnessEntry] = []
        kinds = [kind] if kind is not None else list(_KINDS)
        for kind_ in kinds:
            for entry in self.entries.get(kind_, {}).values():
                if scope and entry.scope != "global" and not entry.id.startswith("global:"):
                    continue
                out.append(entry)
        return out

    def put(self, entry: HarnessEntry) -> None:
        if entry.kind not in _KINDS:
            raise ValueError(f"unsupported harness kind: {entry.kind!r}")
        self.entries[entry.kind][entry.id] = entry
        self.save()

    def delete(self, kind: HarnessKind, id: str) -> None:
        self.entries.get(kind, {}).pop(id, None)
        self.save()


def _resolve_global_flag(global_: bool = False, extra: dict[str, Any] | None = None) -> bool:
    extra = dict(extra or {})
    if "global" in extra:
        value = extra.pop("global")
        if not isinstance(value, bool):
            raise TypeError(f"global must be a bool, got {type(value).__name__}")
        global_ = value
    if extra:
        unexpected = next(iter(extra))
        raise TypeError(f"unexpected keyword argument {unexpected!r}")
    return bool(global_)


def get_harness_state(*, global_: bool = False, in_memory: bool = False) -> HarnessState:
    key = (_state_file(global_=global_), global_)
    cached = _state_cache.get(key)
    if cached is not None:
        cached._sync_from_disk()
        return cached
    state = HarnessState(scope="global" if global_ else "local", in_memory=in_memory)
    _state_cache[key] = state
    return state
