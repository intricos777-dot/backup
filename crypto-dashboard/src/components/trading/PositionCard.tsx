// Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
import { cn } from '../../lib/utils';
import { formatCurrency, formatNumber, formatPercent, getPnlColor, getPnlBgColor } from '../../lib/utils';
import { TrendingUp, TrendingDown, X } from 'lucide-react';
import { Button } from '../ui/Button';
import { usePlaceOrder } from '../../hooks/useApi';

interface PositionCardProps {
  symbol: string;
  side: 'long' | 'short';
  amount: number;
  entryPrice: number;
  markPrice: number;
  pnl: number;
  pnlPercent: number;
  leverage?: number;
}

export function PositionCard({ symbol, side, amount, entryPrice, markPrice, pnl, pnlPercent, leverage }: PositionCardProps) {
  const isLong = side === 'long';
  const pnlPositive = pnl >= 0;
  const { mutate: placeOrder, isPending } = usePlaceOrder();

  const handleClose = () => {
    placeOrder({
      symbol,
      side: isLong ? 'sell' : 'buy',
      type: 'market',
      amount,
    });
  };

  return (
    <div className={cn('rounded-lg border bg-card p-4', getPnlBgColor(pnl))}>
      <div className="flex items-start justify-between mb-3">
        <div className="flex items-center gap-2">
          <span className="font-mono text-lg font-semibold">{symbol}</span>
          <span className={cn('text-xs font-medium px-2 py-0.5 rounded', isLong ? 'bg-green-100 text-green-700 dark:bg-green-900/30 dark:text-green-400' : 'bg-red-100 text-red-700 dark:bg-red-900/30 dark:text-red-400')}>
            {isLong ? 'LONG' : 'SHORT'}
          </span>
          {leverage && (
            <span className="text-xs font-medium px-2 py-0.5 rounded bg-muted text-muted-foreground">
              {leverage}x
            </span>
          )}
        </div>
        <div className="flex items-center gap-2">
          <div className={cn('text-right', getPnlColor(pnl))}>
            <p className="font-mono font-semibold">{formatCurrency(pnl)}</p>
            <p className="text-sm">{formatPercent(pnlPercent)}</p>
          </div>
          <Button variant="ghost" size="icon" onClick={handleClose} disabled={isPending} aria-label="Close position">
            <X className="h-4 w-4" />
          </Button>
        </div>
      </div>

      <div className="grid grid-cols-3 gap-4 text-sm">
        <div>
          <p className="text-muted-foreground">Size</p>
          <p className="font-mono font-medium">{formatNumber(amount)}</p>
        </div>
        <div>
          <p className="text-muted-foreground">Entry</p>
          <p className="font-mono font-medium">{formatCurrency(entryPrice)}</p>
        </div>
        <div>
          <p className="text-muted-foreground">Mark</p>
          <p className="font-mono font-medium">{formatCurrency(markPrice)}</p>
        </div>
      </div>

      <div className="mt-3 pt-3 border-t flex items-center justify-between">
        <div className="flex items-center gap-2">
          {pnlPositive ? (
            <TrendingUp className="h-4 w-4 text-green-500" />
          ) : (
            <TrendingDown className="h-4 w-4 text-red-500" />
          )}
          <span className={cn('text-sm font-medium', getPnlColor(pnl))}>
            {pnlPositive ? 'Profit' : 'Loss'}
          </span>
        </div>
        <Button variant="outline" size="sm" onClick={handleClose} disabled={isPending}>
          Close {isPending ? '...' : 'Position'}
        </Button>
      </div>
    </div>
  );
}