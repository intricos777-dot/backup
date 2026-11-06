// Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
import { cn } from '../../lib/utils';
import { formatCurrency, formatNumber } from '../../lib/utils';

interface BalanceCardProps {
  asset: string;
  free: number;
  locked: number;
  total: number;
  usdValue?: number;
  change24h?: number;
}

export function BalanceCard({ asset, free, locked, total, usdValue, change24h }: BalanceCardProps) {
  const isPositive = (change24h ?? 0) >= 0;

  return (
    <div className="rounded-lg border bg-card p-4 hover:shadow-md transition-shadow">
      <div className="flex items-center justify-between mb-2">
        <span className="font-mono text-lg font-semibold">{asset}</span>
        {change24h !== undefined && (
          <span className={cn('text-xs font-medium px-2 py-0.5 rounded', isPositive ? 'text-green-600 bg-green-100 dark:bg-green-900/30' : 'text-red-600 bg-red-100 dark:bg-red-900/30')}>
            {isPositive ? '+' : ''}{change24h.toFixed(2)}%
          </span>
        )}
      </div>
      <div className="space-y-1">
        <div className="flex justify-between text-sm">
          <span className="text-muted-foreground">Available</span>
          <span className="font-mono font-medium">{formatNumber(free)}</span>
        </div>
        <div className="flex justify-between text-sm">
          <span className="text-muted-foreground">Locked</span>
          <span className="font-mono font-medium">{formatNumber(locked)}</span>
        </div>
        <div className="flex justify-between text-sm border-t pt-1">
          <span className="text-muted-foreground">Total</span>
          <span className="font-mono font-medium">{formatNumber(total)}</span>
        </div>
        {usdValue !== undefined && (
          <div className="flex justify-between text-sm text-muted-foreground pt-1">
            <span>≈ USD Value</span>
            <span className="font-medium">{formatCurrency(usdValue)}</span>
          </div>
        )}
      </div>
    </div>
  );
}