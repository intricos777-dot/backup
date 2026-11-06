// Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
import "dotenv/config";
import winston from "winston";

export const logger = winston.createLogger({
  level: process.env.LOG_LEVEL || "info",
  format: winston.format.combine(
    winston.format.timestamp(),
    winston.format.colorize(),
    winston.format.printf(({ timestamp, level, message }) => {
      return `[${timestamp}] ${level}: ${message}`;
    }),
  ),
  transports: [new winston.transports.Console()],
});

export interface KrakenConfig {
  apiKey: string;
  apiSecret: string;
  baseUrl: string;
  wsUrl: string;
}

export interface CoinbaseConfig {
  apiKey: string;
  apiSecret: string;
  walletId: string;
  destinationEmail: string;
  ethWalletAddress: string;
  btcWalletAddress: string;
}

export interface CoinbaseExchangeConfig {
  apiKey: string;
  apiSecret: string;
  passphrase?: string;
}

export interface OpenseaConfig {
  apiKey?: string;
  network: "mainnet" | "rinkeby" | "goerli" | "polygon" | "arbitrum";
  transferProxyAddress?: string;
}

export interface BurnConfig {
  privateKey: string;
  category: string;
  contractAddress: string;
  network: string;
}

export interface BotConfig {
  strategy: string;
  gridLevels: number;
  gridSpreadPct: number;
  maxPositionSizeUsdt: number;
  minProfitThresholdUsdt: number;
  tradeIntervalMinutes: number;
  exchange: string;
  profitAsset: string;
  compoundProfits: boolean;
  reinvestThresholdUsdt: number;
  autoDiscoverAssets: boolean;
  excludeStaked: boolean;
  maxActivePairs: number;
  capitalAllocationPct: number;
}

export interface FaucetConfig {
  enabledFaucets: string[];
  headless: boolean;
  autoClaimIntervalMinutes: number;
  sweepThresholdUsd: number;
  maxConcurrentFaucets: number;
  swapTarget: string;
}

export interface MiningRigConfig {
  enabled: boolean;
  algo: string;
  pool: string;
  wallet: string;
  threads: number;
  cpuAffinity: string;
  retryPauseSeconds: number;
  autoRestart: boolean;
  maxRetries: number;
  logPath: string;
}

export interface AppConfig {
  kraken: KrakenConfig;
  coinbase: CoinbaseConfig;
  coinbaseExchange: CoinbaseExchangeConfig;
  burn: BurnConfig;
  opensea: OpenseaConfig;
  bot: BotConfig;
  faucets: FaucetConfig;
  mining: MiningRigConfig;
}

export function loadConfig(): AppConfig {
  return {
    kraken: {
      apiKey: env("KRAKEN_API_KEY", ""),
      apiSecret: env("KRAKEN_API_SECRET", ""),
      baseUrl: env("KRAKEN_BASE_URL", "https://api.kraken.com"),
      wsUrl: env("KRAKEN_WS_URL", "wss://ws.kraken.com"),
    },
    coinbase: {
      apiKey: env("COINBASE_API_KEY", ""),
      apiSecret: env("COINBASE_API_SECRET", ""),
      walletId: env("COINBASE_WALLET_ID", ""),
      destinationEmail: env("PROFIT_DESTINATION_EMAIL", ""),
      ethWalletAddress: env("ETH_WALLET_ADDRESS", ""),
      btcWalletAddress: env("BTC_WALLET_ADDRESS", ""),
    },
    coinbaseExchange: {
      apiKey: env("COINBASE_EXCHANGE_API_KEY", ""),
      apiSecret: env("COINBASE_EXCHANGE_API_SECRET", ""),
      passphrase: env("COINBASE_EXCHANGE_PASSPHRASE", ""),
    },
    opensea: {
      apiKey: env("OPENSEA_API_KEY", ""),
      network: env("OPENSEA_NETWORK", "mainnet") as "mainnet" | "rinkeby" | "goerli" | "polygon" | "arbitrum",
      transferProxyAddress: env("OPENSEA_TRANSFER_PROXY", ""),
    },
    burn: {
      privateKey: env("BURN_PRIVATE_KEY", ""),
      category: env("BURN_CATEGORY", ""),
      contractAddress: env("BURN_CONTRACT_ADDRESS", ""),
      network: env("BCH_NETWORK", "mainnet"),
    },
    bot: {
      strategy: env("STRATEGY", "grid"),
      gridLevels: Number(env("GRID_LEVELS", "3")),
      gridSpreadPct: Number(env("GRID_SPREAD_PCT", "1.5")),
      maxPositionSizeUsdt: Number(env("MAX_POSITION_SIZE_USDT", "10")),
      minProfitThresholdUsdt: Number(env("MIN_PROFIT_THRESHOLD_USDT", "1")),
      tradeIntervalMinutes: Number(env("TRADE_INTERVAL_MINUTES", "15")),
      exchange: env("TRADING_EXCHANGE", "coinbase"),
      profitAsset: env("PROFIT_ASSET", "ETH"),
      compoundProfits: env("COMPOUND_PROFITS", "true") === "true",
      reinvestThresholdUsdt: Number(env("REINVEST_THRESHOLD_USDT", "5")),
      autoDiscoverAssets: env("AUTO_DISCOVER_ASSETS", "true") === "true",
      excludeStaked: env("EXCLUDE_STAKED", "true") === "true",
      maxActivePairs: Number(env("MAX_ACTIVE_PAIRS", "10")),
      capitalAllocationPct: Number(env("CAPITAL_ALLOCATION_PCT", "80")),
    },
    faucets: {
      enabledFaucets: env("FAUCETS_ENABLED", "freebitco,cointiply").split(",").map(s => s.trim()),
      headless: env("FAUCETS_HEADLESS", "true") === "true",
      autoClaimIntervalMinutes: Number(env("FAUCETS_CLAIM_INTERVAL", "60")),
      sweepThresholdUsd: Number(env("FAUCETS_SWEEP_THRESHOLD_USD", "1")),
      maxConcurrentFaucets: Number(env("FAUCETS_MAX_CONCURRENT", "3")),
      swapTarget: env("FAUCETS_SWAP_TARGET", "LTC"),
    },
    mining: {
      enabled: env("MINING_ENABLED", "false") === "true",
      algo: env("MINING_ALGO", "sha256d"),
      pool: env("MINING_POOL", "stratum+tcp://solo.ckpool.org:3333"),
      wallet: env("MINING_WALLET", ""),
      threads: Number(env("MINING_THREADS", "4")),
      cpuAffinity: env("MINING_CPU_AFFINITY", "0xF"),
      retryPauseSeconds: Number(env("MINING_RETRY_PAUSE", "10")),
      autoRestart: env("MINING_AUTO_RESTART", "true") === "true",
      maxRetries: Number(env("MINING_MAX_RETRIES", "10")),
      logPath: env("MINING_LOG_PATH", "/tmp/crypto-bot-mining.log"),
    },
  };
}

function env(key: string, fallback: string): string {
  return process.env[key] || fallback;
}
