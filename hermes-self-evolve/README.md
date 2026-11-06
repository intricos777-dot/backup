<!-- Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work -->
# Hermes Self-Evolve

Local-only self-evolving behavior layer for Hermes, built on Lia.CLI task tracking and Hermes session learning.

## Components
- `src/evolver.ts` — pattern learning from Hermes events
- `src/supervisor.ts` — Lia.CLI-compatible task tracker bridge
- `src/cli.ts` — CLI for delegate/start/done/fail/evolve/suggest/prune/export

## Usage
```bash
npx tsx src/cli.ts delegate my-project "new feature"
npx tsx src/cli.ts start task-1 hermes-agent
npx tsx src/cli.ts done task-1 "completed"
npx tsx src/cli.ts evolve
npx tsx src/cli.ts suggest "task:create"
```

## Wrappers
```bash
bash scripts/self-heal-evolve.sh
bash scripts/debug-evolve.sh
bash scripts/bde-evolve-patrol.sh
```

## Notes
- All data stored under `~/.hermes-self-evolve/`
- Designed as local-only replacement for Hermes self-evolution behavior
- Integrates with Lia.CLI task tracker schema
