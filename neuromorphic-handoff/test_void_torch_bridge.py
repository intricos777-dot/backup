#!/usr/bin/env python3
# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
"""Tests for void_torch_bridge.py and torch_mcp_server.py.

These cover the Void ↔ torch integration: the HTTP client wrapper, the
temp-file handling that keeps filenames clean, and the MCP server contract
(no stdout writes, tools never raise).

No live void-bridge is required — the HTTP layer is stubbed.
"""

import json
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parent))

import torch as torchmod
import void_torch_bridge as V


# ------------------------------------------------------------------ fixtures

@pytest.fixture(autouse=True)
def isolated_torch_dir(tmp_path, monkeypatch):
    """Point TORCH_DIR at a temp dir so tests never touch ~/.hermes/torches."""
    d = tmp_path / "torches"
    d.mkdir()
    monkeypatch.setattr(torchmod, "TORCH_DIR", d)
    monkeypatch.setattr(V, "TORCH_DIR", d, raising=False)
    return d


@pytest.fixture
def fake_workspace(monkeypatch):
    """Stub the void-bridge HTTP layer with an in-memory workspace."""
    files = {
        "proj/README.md": "# Readme\n\nhello\n",
        "proj/notes.txt": "some notes\n",
    }

    def fake_request(method, path, body=None):
        if path == "/health":
            return {"ok": True, "root": "/fake"}
        if path.startswith("/read"):
            import urllib.parse
            q = urllib.parse.parse_qs(urllib.parse.urlparse(path).query)
            p = q["path"][0]
            if p not in files:
                raise RuntimeError(f"void-bridge returned 400: no such file {p}")
            return {"path": p, "content": files[p]}
        if path == "/write":
            files[body["path"]] = body["content"]
            return {"written": body["path"], "sha1": "deadbeef"}
        if path.startswith("/tree"):
            import urllib.parse
            q = urllib.parse.parse_qs(urllib.parse.urlparse(path).query)
            p = q.get("path", ["."])[0]
            if p not in (".", "proj"):
                raise RuntimeError(f"void-bridge returned 400: no such dir {p}")
            return {"path": p, "nodes": [{"name": "proj", "dir": True}]}
        if path == "/search":
            return {"matches": [], "count": 0, "engine": "stub"}
        raise AssertionError(f"unexpected request: {method} {path}")

    monkeypatch.setattr(V, "_request", fake_request)
    return files


# ------------------------------------------------------------------ token handling

class TestResolveToken:
    def test_env_token_wins(self, monkeypatch):
        monkeypatch.setenv("VOID_BRIDGE_TOKEN", "envtoken")
        assert V.resolve_token() == "envtoken"

    def test_falls_back_to_token_file(self, monkeypatch, tmp_path):
        monkeypatch.delenv("VOID_BRIDGE_TOKEN", raising=False)
        token_file = tmp_path / "token"
        token_file.write_text("filetoken\n")
        monkeypatch.setattr(V, "TOKEN_FILE", token_file)
        assert V.resolve_token() == "filetoken"

    def test_raises_when_absent(self, monkeypatch, tmp_path):
        """Must raise, not sys.exit — the MCP server imports this module."""
        monkeypatch.delenv("VOID_BRIDGE_TOKEN", raising=False)
        monkeypatch.setattr(V, "TOKEN_FILE", tmp_path / "missing")
        with pytest.raises(RuntimeError, match="VOID_BRIDGE_TOKEN"):
            V.resolve_token()

    def test_module_import_never_exits(self):
        """Importing the module must not terminate the host process."""
        assert callable(V.resolve_token)


# ------------------------------------------------------------------ create

class TestTorchCreate:
    def test_create_from_workspace_files(self, fake_workspace):
        t = V.torch_create("proj-torch", ["proj/README.md", "proj/notes.txt"],
                           "from workspace")
        assert t.file_count == 2
        assert t.description == "from workspace"

    def test_filenames_have_no_temp_prefix(self, fake_workspace):
        """Temp-file naming must not leak into the torch."""
        t = V.torch_create("proj-torch", ["proj/README.md"])
        names = sorted(f.name for f in t.files_dir.iterdir())
        assert names == ["README.md"]
        assert not any("void_torch" in n for n in names)

    def test_content_survives_round_trip(self, fake_workspace):
        t = V.torch_create("proj-torch", ["proj/notes.txt"])
        assert (t.files_dir / "notes.txt").read_text() == "some notes\n"

    def test_missing_workspace_file_raises(self, fake_workspace):
        with pytest.raises(RuntimeError):
            V.torch_create("proj-torch", ["proj/absent.md"])

    def test_no_temp_dirs_left_behind(self, fake_workspace, tmp_path):
        import tempfile
        before = set(Path(tempfile.gettempdir()).glob("void_torch_*"))
        V.torch_create("proj-torch", ["proj/README.md"])
        after = set(Path(tempfile.gettempdir()).glob("void_torch_*"))
        assert after == before


# ------------------------------------------------------------------ deploy

class TestTorchDeploy:
    def test_deploy_writes_into_workspace(self, fake_workspace):
        V.torch_create("proj-torch", ["proj/README.md"])
        deployed = V.torch_deploy("proj-torch", "out/dir")
        assert deployed == ["out/dir/README.md"]
        assert fake_workspace["out/dir/README.md"] == "# Readme\n\nhello\n"

    def test_deploy_to_root_when_path_empty(self, fake_workspace):
        V.torch_create("proj-torch", ["proj/README.md"])
        deployed = V.torch_deploy("proj-torch", None)
        assert deployed == ["README.md"]

    def test_deploy_missing_torch_raises(self, fake_workspace):
        with pytest.raises(FileNotFoundError):
            V.torch_deploy("no-such-torch", "out")

    def test_deploy_torch_without_files_raises(self, fake_workspace, tmp_path):
        """A torch dir with no files/ must raise, not sys.exit."""
        empty = torchmod.TORCH_DIR / "empty-torch"
        empty.mkdir(parents=True)
        (empty / "torch.toml").write_text('torch_id = "x"\nproject = "empty-torch"\n')
        with pytest.raises(FileNotFoundError, match="no files"):
            V.torch_deploy("empty-torch", "out")


# ------------------------------------------------------------------ sync

class TestTorchSync:
    def test_sync_adds_files(self, fake_workspace):
        t = V.torch_create("proj-torch", ["proj/README.md"])
        assert t.file_count == 1
        t2 = V.torch_sync("proj-torch", ["proj/notes.txt"])
        assert t2.file_count == 2

    def test_sync_keeps_clean_filenames(self, fake_workspace):
        V.torch_create("proj-torch", ["proj/README.md"])
        V.torch_sync("proj-torch", ["proj/notes.txt"])
        t = torchmod.NeuromorphicTorch.load("proj-torch")
        names = sorted(f.name for f in t.files_dir.iterdir())
        assert names == ["README.md", "notes.txt"]


# ------------------------------------------------------------------ MCP contract

class TestMcpServerContract:
    """The MCP server's two hard rules: no stdout writes, never raise."""

    def test_safe_wraps_exceptions_as_json(self):
        import torch_mcp_server as M
        out = M._safe(lambda: (_ for _ in ()).throw(ValueError("boom")))
        payload = json.loads(out)
        assert "ValueError: boom" in payload["error"]

    def test_safe_passes_through_success(self):
        import torch_mcp_server as M
        assert M._safe(lambda: "ok") == "ok"

    def test_tools_return_error_json_not_raise(self, fake_workspace):
        """A tool hitting a bad path must answer, not tear down the stream."""
        import torch_mcp_server as M
        out = M.void_tree(path="does/not/exist")
        payload = json.loads(out)
        assert "error" in payload

    def test_all_tools_declare_a_docstring(self):
        """Every MCP tool needs a description for clients to display."""
        import torch_mcp_server as M
        for name in dir(M):
            fn = getattr(M, name)
            if callable(fn) and name.startswith(("torch_", "void_")):
                assert fn.__doc__, f"{name} has no docstring"

    def test_expected_tool_set_present(self):
        import torch_mcp_server as M
        expected = {
            "torch_list", "torch_status", "torch_create", "torch_deploy",
            "torch_sync", "torch_add_agent", "torch_set_direction", "torch_pack",
            "void_read", "void_write", "void_search", "void_tree", "void_health",
        }
        present = {n for n in dir(M) if n.startswith(("torch_", "void_"))}
        assert expected <= present


class TestNoStdoutPollution:
    """Nothing in the library layer may print to stdout."""

    def test_create_writes_nothing_to_stdout(self, fake_workspace, capsys):
        V.torch_create("proj-torch", ["proj/README.md"])
        assert capsys.readouterr().out == ""

    def test_deploy_writes_nothing_to_stdout(self, fake_workspace, capsys):
        V.torch_create("proj-torch", ["proj/README.md"])
        capsys.readouterr()
        V.torch_deploy("proj-torch", "out")
        assert capsys.readouterr().out == ""

    def test_sync_writes_nothing_to_stdout(self, fake_workspace, capsys):
        V.torch_create("proj-torch", ["proj/README.md"])
        capsys.readouterr()
        V.torch_sync("proj-torch", ["proj/notes.txt"])
        assert capsys.readouterr().out == ""

    def test_diagnostics_do_go_to_stderr(self, fake_workspace, capsys):
        V.torch_create("proj-torch", ["proj/README.md"])
        assert "Created torch" in capsys.readouterr().err
