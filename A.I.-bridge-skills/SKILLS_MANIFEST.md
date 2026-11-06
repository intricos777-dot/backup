<!-- Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work -->
# Skills Manifest

This file indexes skill and bridge entries. It is populated as entries are
added under `skills/` and `bridges/`.

## Template fields

| Field            | Description                                        |
| ---------------- | -------------------------------------------------- |
| Skill name       | Short, unique name for the entry                   |
| Bridge target AI | Which AI the entry bridges to, or "none" for skills |
| Description      | One-line factual summary                           |
| Status           | e.g. `planned`, `in progress`, `working`, or `template` |

## Register

| Skill name | Bridge target AI | Description | Status |
| ---------- | ---------------- | ----------- | ------ |
| [Hermes Agent](skills/hermes-agent.md) | Hermes | Local tool-calling agent CLI v0.19.0 with skills, sessions, and MCP support. | working |
| [Lia Personality Engine](skills/lia-personality-engine.md) | Lia | `lia-cli` chat/persona engine with builtin, Ollama, and OpenAI backends. | working |
| [Local Ollama Runtime](skills/local-ollama-runtime.md) | Lia / Hermes | Local Ollama server and open-weights model for the Lia local build. | in progress |
| [Blood Build Theme](skills/blood-build-theme.md) | none | Applies the black/red Blood visuals to terminals, editors, GTK, and KDE icons. | working |
| [Lia Inbox Collector](bridges/lia-inbox-collector.md) | Lia | Bearer-token localhost inbox for captured ideas at `127.0.0.1:4124`. | working |
| [Void Bridge](bridges/void-bridge.md) | Lia / local agents | Bearer-token control surface over `/home/sin/Projects` at `127.0.0.1:8787`. | working |
| [Supercode Local](bridges/supercode-local.md) | Supercode | Installed `supercode-cli` 0.1.99 launcher; login and project init pending. | in progress |
| [Nous Portal](bridges/nous-portal.md) | Nous / Hermes / Lia | Shared Portal inference token; missing until interactive login. | blocked |