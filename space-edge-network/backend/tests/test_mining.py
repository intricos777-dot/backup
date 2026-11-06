# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import unittest
from satellite.mining.worker import WalletEntry, MinerConfig, CpuMiningWorker
from ground.miner.cuda_controller import CudaMinerConfig, CudaMiningController
from backend.app.services.encryption import encrypt_text, decrypt_text

class TestMiningConfig(unittest.TestCase):
    def test_cpu_miner_wallets(self):
        cfg = MinerConfig(wallets=[
            WalletEntry(coin="LTC", wallet="ltc1q...", worker="sat-1"),
            WalletEntry(coin="DOGE", wallet="D5...", worker="sat-1"),
        ])
        self.assertEqual(len(cfg.wallets), 2)
        self.assertEqual(cfg.primary.coin, "LTC")

    def test_gpu_miner_config(self):
        cfg = CudaMinerConfig(coin="BTC", wallet="bc1q...", device_index=0)
        self.assertEqual(cfg.device_index, 0)

    def test_encrypted_wallet_roundtrip(self):
        key = b"0" * 32
        blob = encrypt_text("super-secret-wallet", key=key)
        self.assertIsInstance(blob, str)
        plain = decrypt_text(blob, key=key)
        self.assertEqual(plain, "super-secret-wallet")

if __name__ == "__main__":
    unittest.main()
