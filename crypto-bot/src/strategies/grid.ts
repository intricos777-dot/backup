// Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
import { Exchange } from "../exchanges/base.js";
import { Strategy, Signal } from "./base.js";

interface GridLevel {
  price: number;
  size: number;
  side: "buy" | "sell";
}

export class GridStrategy extends Strategy {
  private levels: GridLevel[] = [];
  private symbol: string = "";
  private quoteAsset: string = "";

  name(): string {
    return "Grid";
  }

  async init(
    symbol: string,
    levels: number,
    spreadPct: number,
    totalUsdt: number,
  ): Promise<void> {
    this.symbol = symbol;
    this.quoteAsset = symbol.split("-")[1] || "USD";

    const ticker = await this.exchange.fetchTicker(symbol);
    const mid = (ticker.bid + ticker.ask) / 2;
    const step = spreadPct / 100;

    this.levels = [];
    for (let i = 1; i <= levels; i++) {
      const buyPrice = mid * (1 - step * i);
      const sellPrice = mid * (1 + step * i);
      const size = totalUsdt / (levels * 2) / buyPrice;
      this.levels.push(
        { price: buyPrice, size, side: "buy" },
        { price: sellPrice, size, side: "sell" },
      );
    }

    this.log(
      `Grid initialized: ${levels}x2 levels around $${mid} (±${spreadPct}% step)`,
    );
  }

  async evaluate(): Promise<Signal[]> {
    const signals: Signal[] = [];
    const openOrders = await this.exchange.fetchOpenOrders("ALL");

    for (const level of this.levels) {
      const alreadyOpen = openOrders.some(
        (o) =>
          Math.abs(o.price - level.price) / level.price < 0.001 &&
          o.side === level.side,
      );

      if (!alreadyOpen) {
        signals.push({
          action: level.side,
          symbol: this.symbol,
          amount: level.size,
          price: level.price,
          reason: `Grid ${level.side} ${this.symbol} at $${level.price.toFixed(2)}`,
        });
      }
    }

    return signals;
  }
}
