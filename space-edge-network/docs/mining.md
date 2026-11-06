<!-- Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work -->
# Mining Integration

- CPU miner configs are stored in `POST /v1/mining/wallets`
- Wallet secrets are encrypted at rest via AES-GCM
- Satellite edge nodes can run `CpuMiningWorker` for LTC/DOGE scrypt-family work
- Ground nodes can run `CudaMiningController` for BTC SHA256d work
- Funds route to wallet addresses stored in miner configs
