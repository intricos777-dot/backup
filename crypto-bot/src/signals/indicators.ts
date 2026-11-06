// Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
export interface OHLCV {
  timestamp: number;
  open: number;
  high: number;
  low: number;
  close: number;
  volume: number;
}

export function sma(values: number[], period: number): number[] {
  const result: number[] = [];
  for (let i = 0; i < values.length; i++) {
    if (i < period - 1) {
      result.push(NaN);
    } else {
      const sum = values.slice(i - period + 1, i + 1).reduce((a, b) => a + b, 0);
      result.push(sum / period);
    }
  }
  return result;
}

export function ema(values: number[], period: number): number[] {
  const result: number[] = [];
  const multiplier = 2 / (period + 1);
  for (let i = 0; i < values.length; i++) {
    if (i === 0) {
      result.push(values[0]);
    } else if (i < period) {
      result.push((values[i] * multiplier) + (result[i - 1] * (1 - multiplier)));
    } else {
      result.push((values[i] * multiplier) + (result[i - 1] * (1 - multiplier)));
    }
  }
  return result;
}

export function rsi(values: number[], period: number = 14): number[] {
  const result: number[] = [];
  const gains: number[] = [];
  const losses: number[] = [];

  for (let i = 1; i < values.length; i++) {
    const change = values[i] - values[i - 1];
    gains.push(change > 0 ? change : 0);
    losses.push(change < 0 ? Math.abs(change) : 0);
  }

  for (let i = 0; i < gains.length; i++) {
    if (i < period - 1) {
      result.push(NaN);
    } else if (i === period - 1) {
      const avgGain = gains.slice(0, period).reduce((a, b) => a + b, 0) / period;
      const avgLoss = losses.slice(0, period).reduce((a, b) => a + b, 0) / period;
      const rs = avgLoss === 0 ? 100 : avgGain / avgLoss;
      result.push(100 - (100 / (1 + rs)));
    } else {
      const prevAvgGain = (result[i - 1] / 100) * (period - 1);
      const prevAvgLoss = ((100 - result[i - 1]) / 100) * (period - 1);
      const avgGain = (prevAvgGain * (period - 1) + gains[i]) / period;
      const avgLoss = (prevAvgLoss * (period - 1) + losses[i]) / period;
      const rs = avgLoss === 0 ? 100 : avgGain / avgLoss;
      result.push(100 - (100 / (1 + rs)));
    }
  }
  return [NaN, ...result];
}

export function macd(values: number[], fast = 12, slow = 26, signal = 9): {
  macd: number[];
  signalLine: number[];
  histogram: number[];
} {
  const fastEMA = ema(values, fast);
  const slowEMA = ema(values, slow);
  const macdLine = fastEMA.map((v, i) => v - slowEMA[i]);
  const signalLine = ema(macdLine, signal);
  const histogram = macdLine.map((v, i) => v - signalLine[i]);
  return { macd: macdLine, signalLine, histogram };
}

export function bollingerBands(values: number[], period: number = 20, stdDev: number = 2): {
  upper: number[];
  middle: number[];
  lower: number[];
} {
  const middle = sma(values, period);
  const upper: number[] = [];
  const lower: number[] = [];

  for (let i = 0; i < values.length; i++) {
    if (i < period - 1) {
      upper.push(NaN);
      lower.push(NaN);
    } else {
      const slice = values.slice(i - period + 1, i + 1);
      const mean = middle[i];
      const variance = slice.reduce((sum, v) => sum + Math.pow(v - mean, 2), 0) / period;
      const sd = Math.sqrt(variance);
      upper.push(mean + stdDev * sd);
      lower.push(mean - stdDev * sd);
    }
  }
  return { upper, middle, lower };
}

export function atr(candles: OHLCV[], period: number = 14): number[] {
  const trueRanges: number[] = [];
  for (let i = 1; i < candles.length; i++) {
    const tr = Math.max(
      candles[i].high - candles[i].low,
      Math.abs(candles[i].high - candles[i - 1].close),
      Math.abs(candles[i].low - candles[i - 1].close)
    );
    trueRanges.push(tr);
  }
  return [NaN, ...ema(trueRanges, period)];
}

export function adx(candles: OHLCV[], period: number = 14): number[] {
  const plusDM: number[] = [];
  const minusDM: number[] = [];
  const tr: number[] = [];

  for (let i = 1; i < candles.length; i++) {
    const upMove = candles[i].high - candles[i - 1].high;
    const downMove = candles[i - 1].low - candles[i].low;
    plusDM.push(upMove > downMove && upMove > 0 ? upMove : 0);
    minusDM.push(downMove > upMove && downMove > 0 ? downMove : 0);
    tr.push(Math.max(
      candles[i].high - candles[i].low,
      Math.abs(candles[i].high - candles[i - 1].close),
      Math.abs(candles[i].low - candles[i - 1].close)
    ));
  }

  const atrVal = ema(tr, period);
  const plusDI = plusDM.map((v, i) => atrVal[i] === 0 ? 0 : (ema(plusDM, period)[i] / atrVal[i]) * 100);
  const minusDI = minusDM.map((v, i) => atrVal[i] === 0 ? 0 : (ema(minusDM, period)[i] / atrVal[i]) * 100);

  const dx = plusDI.map((p, i) => {
    const sum = p + minusDI[i];
    return sum === 0 ? 0 : (Math.abs(p - minusDI[i]) / sum) * 100;
  });

  return [NaN, ...ema(dx.slice(1), period)];
}

export function vwap(candles: OHLCV[]): number[] {
  const result: number[] = [];
  let cumVolume = 0;
  let cumPV = 0;
  for (const c of candles) {
    const typicalPrice = (c.high + c.low + c.close) / 3;
    cumPV += typicalPrice * c.volume;
    cumVolume += c.volume;
    result.push(cumVolume === 0 ? c.close : cumPV / cumVolume);
  }
  return result;
}

export function ichimoku(candles: OHLCV[]): {
  tenkan: number[];
  kijun: number[];
  senkouA: number[];
  senkouB: number[];
  chikou: number[];
} {
  const highs = candles.map(c => c.high);
  const lows = candles.map(c => c.low);

  const tenkan = (period: number) => highs.map((h, i) => {
    if (i < period - 1) return NaN;
    const sliceH = highs.slice(i - period + 1, i + 1);
    const sliceL = lows.slice(i - period + 1, i + 1);
    return (Math.max(...sliceH) + Math.min(...sliceL)) / 2;
  });

  const kijun = tenkan(26);
  const tenkanSen = tenkan(9);

  const senkouA = tenkanSen.map((t, i) => {
    if (i < 25) return NaN;
    return (t + kijun[i]) / 2;
  });

  const senkouB = highs.map((h, i) => {
    if (i < 51) return NaN;
    const sliceH = highs.slice(i - 51, i + 1);
    const sliceL = lows.slice(i - 51, i + 1);
    return (Math.max(...sliceH) + Math.min(...sliceL)) / 2;
  });

  const chikou = candles.map((c, i) => i + 26 < candles.length ? c.close : NaN);

  return { tenkan: tenkanSen, kijun, senkouA, senkouB, chikou };
}