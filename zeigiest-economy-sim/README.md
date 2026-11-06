<!-- Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work -->
# Zeigiest Mixed Economy Sim
Agent-based simulation of fiat + crypto economies with an AI-driven Zeigiest policy layer.

## Structure
- `core/` engine, agent base, variables, experiments, blockchain RPC client
- `domains/mixed_economy/` fiat/crypto agents, Zeigiest policy, macro aggregator
- `configs/` experiment configs
- `results/` outputs

## Run
```
python run_experiment.py
```

## Bitcoin Core
Set env vars to connect to a live node:
- `BITCOIN_RPC_URL`
- `BITCOIN_RPC_USER`
- `BITCOIN_RPC_PASS`
