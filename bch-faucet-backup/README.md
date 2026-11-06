<!-- Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work -->
# BCH Faucet Backup

Git LFS backup for BCH faucet wallet and configuration.

## Files
- `wallet-backup/` - BCHN wallet directory (encrypted)
- `bitcoin.conf.backup` - BCHN config (password redacted)
- `.gitattributes` - LFS tracking rules

## Restore
```bash
git lfs install
git clone <repo-url>
# Copy wallet to ~/.bitcoin-cash/wallets/
# Restore config and update RPC password
```
