<!-- Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work -->
# Neuromorphic Handoff System

## Concept: Agent Torches

A **torch** is a structured handoff bundle that carries files + context between AI agents. Think of it as a "neural packet" — Hermes lights it, OpenCode carries it, Copilot stores it in git.

## Architecture

```
Hermes ──> Torch ──> OpenCode ──> Torch ──> Copilot ──> Git
   │          │           │          │           │         │
   │     [create]      [prepare]   [continue]  [store]   [push]
   │          │           │          │           │         │
   └── Uses `torch.py` to package files + metadata
        └──> ~/.hermes/torches/<project>/
```

## Tools

### `torch.py` — Hermes/Opencode Side

Single source of truth is `torch.py` in this repo. `~/.hermes/scripts/torch` is a
**symlink** to it, not a copy:

```bash
ls -l ~/.hermes/scripts/torch
# -> torch -> /home/livings/Projects/neuromorphic-handoff/torch.py
```

This is deliberate. An earlier copy drifted from the committed file until they
were two different implementations: the committed one exported a class the rest
of the repo did not import, and the deployed one had lost its size limits and
gained an unfiltered `tar.extractall()`. A symlink makes that class of bug
impossible. Edit here, and both paths change together.

If the repo moves, re-point with `./install.sh`.

```bash
# Create a torch (package files for handoff)
torch create darksouls-torch \
    ~/DarkSoulsRemakeTrilogy/Source/DarkSouls1/Public/DarkSouls1.Content.h \
    ~/DarkSoulsRemakeTrilogy/Source/DarkSouls1/Private/DarkSouls1.EngineSubsystems.cpp \
    --description "DS1 combat system"

# Record who has carried it
torch add-agent darksouls-torch opencode

# Add another payload file to an existing torch
torch add-file darksouls-torch ~/notes.md

# Pack / unpack for transport
torch pack darksouls-torch
torch unpack darksouls-torch.tar.gz

# Copy a torch's files into a repo and drop a session context file
torch deploy darksouls-torch /path/to/repo

# Inspect
torch status darksouls-torch   # JSON
torch list                     # all torches
```

Limits are enforced: 10MB per file, 100 files per torch.
`unpack` refuses absolute paths, `..` traversal, symlinks and device nodes.

### `opencode_bridge.py` — OpenCode Integration
Prepares a repo for OpenCode by loading torch files and creating a session context.

```bash
python3 opencode_bridge.py prepare darksouls-torch /path/to/repo
```

Then launch OpenCode in that repo:
```bash
cd /path/to/repo
opencode --prompt "Continue from handoff torch a14789c4bb153638"
```

### `copilot_bridge.py` — GitHub Copilot Integration
Generates ready-to-run commands for Copilot to apply a torch to git.

```bash
python3 copilot_bridge.py darksouls-torch https://github.com/user/repo.git main
```

Copilot can then:
1. Clone the repo
2. Copy files from `~/.hermes/torches/darksouls-torch/files/`
3. Commit with message: `feat: handoff torch a14789c4bb153638 - darksouls-torch`
4. Push to origin

### `handoff-to-opencode.sh` — Shell Wrapper
```bash
chmod +x handoff-to-opencode.sh
./handoff-to-opencode.sh darksouls-torch /path/to/repo "Continue implementation"
```

## Torch Structure

```
~/.hermes/torches/<project>/
├── torch.toml    # Metadata (ID, files, agents, timestamps)
├── handoff.md    # Instructions for next agent
└── files/        # Actual payload
    ├── file1.cpp
    ├── file2.h
    └── ...
```

## Example Workflows

### Hermes → OpenCode → Git
```bash
# Hermes creates torch
torch create ds1-combat \
    ~/DarkSoulsRemakeTrilogy/Source/SoulsEngine/Combat/Public/CombatManager.cpp \
    ~/DarkSoulsRemakeTrilogy/Source/SoulsEngine/Combat/Public/SoulsCombatComponent.h

# Hermes calls OpenCode to continue
handoff-to-opencode.sh ds1-combat ~/DarkSoulsRemakeTrilogy "Finish DS1 combat system"

# OpenCode picks up torch, modifies files
# User commits manually or via Copilot
```

### Hermes → Copilot → Git (Direct)
```bash
# Hermes creates torch
torch create dark-souls-remake ./src/*.cpp ./include/*.h

# Hermes asks Copilot to store it
# (Copilot can run: python3 copilot_bridge.py dark-souls-remake <repo> <branch>)
# Then execute the git commands it outputs
```

### OpenCode → Hermes → Copilot
```bash
# OpenCode finishes work, creates torch
torch create opus-completed ./src/*.cpp

# Hermes reads torch, passes to Copilot for git storage
python3 copilot_bridge.py opus-completed https://github.com/user/repo.git main
# → outputs: git clone, cp, git add, commit, push
```

## Agent Chain Tracking

Torches track which agents have handled them:
```toml
agents = ["Hermes", "OpenCode", "GitHub Copilot"]
```

This creates an audit trail and helps agents understand context lineage.

## Git Integration

### Commit Message Format
```
feat: handoff torch <torch_id> - <project>

Source: <agent_name> agent
Files: <count>
```

### Repository Structure
```
repo/
├── src/                    # Copilot copies torch files here
├── .hermes/torches/        # Optional: store torches in repo
│   └── <project>/
│       ├── torch.toml
│       ├── handoff.md
│       └── files/
└── ...
```

## Advanced: Automate with Cron

```bash
# Auto-handoff completed work every hour
0 * * * * torch pack darksouls-torch && \
         python3 copilot_bridge.py darksouls-torch https://github.com/user/repo.git main > \
         ~/.hermes/cron-output/ds-handoff-$(date +\%Y\%m\%d\%H).txt
```

## Privacy & Security

- Torches are stored locally in `~/.hermes/torches/`
- No telemetry, no external API calls
- All git operations are explicit and user-controlled
- Suitable for private repos (intricos777-dot)

## Void Workspace Integration

`void_torch_bridge.py` (symlinked as `~/.hermes/scripts/void-torch`) connects the
Void editor workspace to the torch system. It reads files from the Void workspace
via the void-bridge HTTP API and creates torches, and deploys torches back into
the workspace.

```bash
# Create a torch from Void workspace files
void-torch create my-project \
    lia-void-workspace/README.md \
    lia-void-workspace/package.json \
    --description "My project handoff"

# Deploy a torch back into the Void workspace
void-torch deploy my-project --path lia-void-workspace/output

# Sync additional files to an existing torch
void-torch sync my-project lia-void-workspace/src/config.mjs

# Read/write/search/tree directly via void-bridge
void-torch read lia-void-workspace/README.md
void-torch write lia-void-workspace/output/notes.md "Hello from torch"
void-torch search "pattern" --path lia-void-workspace
void-torch tree --path lia-void-workspace --depth 2
```

The bridge uses the void-bridge token stored at `~/.hermes/torches/.void_bridge_token`
(0600). The token is read from the running void-bridge process and kept in sync.

## MCP Surface

`torch_mcp_server.py` exposes both sides — torch operations *and* Void workspace
access — as 13 MCP tools, so the editor and any MCP client reach the handoff
pipeline as first-class tools instead of shelling out to the CLI.

```bash
python3 torch_mcp_server.py        # stdio transport
```

| Tool | What |
|---|---|
| `torch_list`, `torch_status` | inspect the handoff store |
| `torch_create`, `torch_sync`, `torch_deploy` | move files Void ⇄ torch |
| `torch_add_agent`, `torch_set_direction` | agent chain + direction |
| `torch_pack` | archive for transport |
| `void_read`, `void_write`, `void_search`, `void_tree`, `void_health` | workspace access via void-bridge |

### Wiring

Registered in both clients:

- **Hermes** — `hermes mcp add torch-handoff --command <python> --args <server>`,
  landing in `~/.hermes/config.yaml` under `mcp_servers`. **Verified working**:
  `hermes mcp test` connects and all 13 tools execute live.
- **Void** — `~/.void-editor/mcp.json`. **Status: spawns but does not connect.**

Void's config schema is stricter than the common `mcpServers` shape. Its stdio
entry requires an explicit `type` discriminator:

```json
{
  "mcpServers": {
    "torch-handoff": {
      "type": "stdio",
      "command": "/home/livings/Projects/void-bridge/.venv/bin/python",
      "args": ["/home/livings/Projects/neuromorphic-handoff/torch_mcp_server.py"],
      "env": { "VOID_BRIDGE_ROOT": "/home/livings/Projects" }
    }
  }
}
```

Allowed keys for the stdio variant: `type`, `command`, `args`, `envFile`, `env`
— `additionalProperties: false`, so extra keys are rejected. Void also accepts
`<workspaceFolder>/.vscode/mcp.json`, and knows `mcp.json` from Cursor
(`~/.cursor/mcp.json`) and Windsurf (`~/.codeium/windsurf/mcp_config.json`).

Both clients use the void-bridge venv's Python
(`~/Projects/void-bridge/.venv/bin/python`), which has the `mcp` SDK. No token
is written into either config — the server reads the 0600 token file.

#### Open issue: Void child processes have no stdio channel

Void picks the config up (it watches the file and spawns a child on change),
but the child gets **stdin and stdout both bound to `/dev/null`** instead of a
pipe pair, so no JSON-RPC can flow. Evidence:

- Void-spawned child: 112 fds, all inherited from the Electron renderer;
  `fd 0 -> /dev/null`, `fd 1 -> /dev/null`, no pipe pair.
- Hermes-spawned child, same command: 8 fds with `pipe:[…]` on 6/7 — works.
- Void's own state store (`state.vscdb`) has zero entries for the server; the
  renderer log never shows an MCP `initialize` handshake.

Void *does* ship a real MCP client (an `initialize` handshake with
`LATEST_PROTOCOL_VERSION` and a 5s timeout in the workbench bundle), so the
capability exists — the wiring is what fails. The renderer has also been
running since before the config file existed.

**Untested fix:** restarting Void. Not done automatically, because restarting
someone's editor is their call. Commands Void exposes that may avoid it:
`mcp.restartServer`, `mcp.resetTrust`, `mcp.resetCachedTools`.

### Server contract

Two rules this server must keep, both learned the hard way:

1. **Nothing may print to stdout.** stdout is the JSON-RPC channel; a stray
   `print()` corrupts the stream. Diagnostics go to stderr (`_log`).
2. **Tools must never raise.** An uncaught exception becomes
   `UnexpectedToolError` and tears down the response stream for the session.
   Every tool body is wrapped in `_safe`, which returns `{"error": ...}` JSON.

## Future Enhancements

- [ ] WebSocket bridge for real-time agent-to-agent handoffs
- [ ] Encrypted torches for sensitive projects
- [ ] Torch merging (combine multiple handoffs)
- [ ] Visual torch graph (agent chain visualization)
- [ ] Integration with Hermes cron jobs for scheduled handoffs
