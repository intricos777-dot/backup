// Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
import { loadConfig } from "../config.js";

export interface CoinbaseWalletStatus {
  configured: boolean;
  destinationEmail: string;
  exchangeKey: boolean;
  sinkReady: boolean;
}

export function getCoinbaseWalletStatus(): CoinbaseWalletStatus {
  const config = loadConfig();
  const coinbase = config.coinbase || {};
  const exchange = config.coinbaseExchange || {};
  return {
    configured: Boolean(coinbase.apiKey && coinbase.apiSecret),
    destinationEmail: coinbase.destinationEmail || "",
    exchangeKey: Boolean(exchange.apiKey && exchange.apiSecret),
    sinkReady: Boolean(coinbase.destinationEmail || coinbase.ethWalletAddress || coinbase.btcWalletAddress),
  };
}

export function formatWalletStatus(status: CoinbaseWalletStatus): string {
  const lines = [
    "=== Coinbase Wallet ===",
    `configured: ${status.configured}`,
    `destination_email: ${status.destinationEmail || "(not set)"}`,
    `exchange_key: ${status.exchangeKey}`,
    `sink_ready: ${status.sinkReady}`,
  ];
  return lines.join("\n");
}
