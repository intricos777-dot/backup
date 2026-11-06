// Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
import { Exchange } from "../exchanges/base.js";

export interface Signal {
  action: "buy" | "sell" | "hold";
  symbol: string;
  amount: number;
  price?: number;
  reason: string;
}

export abstract class Strategy {
  protected exchange: Exchange;

  constructor(exchange: Exchange) {
    this.exchange = exchange;
  }

  abstract name(): string;

  abstract evaluate(): Promise<Signal[]>;

  protected async log(msg: string): Promise<void> {
    const { logger } = await import("../config/default.js");
    logger.info(`[${this.name()}] ${msg}`);
  }
}
