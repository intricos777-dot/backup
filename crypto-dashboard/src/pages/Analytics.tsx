// Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
import { useBotStatus, usePositions } from '../hooks/useApi';
import { Card, CardContent, CardHeader, CardTitle } from '../components/ui/Card';
import { formatCurrency, formatPercent, getPnlColor, cn } from '../lib/utils';
import { TrendingUp, TrendingDown, BarChart3, PieChart, Target, Activity } from 'lucide-react';

export function Analytics() {
  const { data: botStatus } = useBotStatus();
  const { data: positionsData } = usePositions();

  const balances = botStatus?.balances || [];
  const positions = positionsData?.positions || [];
  const totalValue = balances.reduce((sum, b) => sum + (b.usdValue || 0), 0);
  const longPositions = positions.filter((p) => p.side === 'long');
  const shortPositions = positions.filter((p) => p.side === 'short');
  const longPnl = longPositions.reduce((sum, p) => sum + p.pnl, 0);
  const shortPnl = shortPositions.reduce((sum, p) => sum + p.pnl, 0);

  const topAsset = balances
    .filter((b) => b.total > 0)
    .sort((a, b) => (b.usdValue || 0) - (a.usdValue || 0))[0];

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-3xl font-bold tracking-tight">Analytics</h1>
        <p className="text-muted-foreground">Performance metrics and portfolio breakdown</p>
      </div>

      <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-4">
        <Card>
          <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
            <CardTitle className="text-sm font-medium">Win Rate</CardTitle>
            <Target className="h-4 w-4 text-muted-foreground" />
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold">
              {positions.length > 0
                ? formatPercent((positions.filter((p) => p.pnl >= 0).length / positions.length) * 100, 0)
                : '0%'}
            </div>
            <p className="text-xs text-muted-foreground">{positions.filter((p) => p.pnl >= 0).length} winning / {positions.length} total</p>
          </CardContent>
        </Card>
        <Card>
          <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
            <CardTitle className="text-sm font-medium">Long P&L</CardTitle>
            <TrendingUp className="h-4 w-4 text-muted-foreground" />
          </CardHeader>
          <CardContent>
            <div className={cn('text-2xl font-bold', getPnlColor(longPnl))}>
              {formatCurrency(longPnl)}
            </div>
            <p className="text-xs text-muted-foreground">{longPositions.length} long positions</p>
          </CardContent>
        </Card>
        <Card>
          <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
            <CardTitle className="text-sm font-medium">Short P&L</CardTitle>
            <TrendingDown className="h-4 w-4 text-muted-foreground" />
          </CardHeader>
          <CardContent>
            <div className={cn('text-2xl font-bold', getPnlColor(shortPnl))}>
              {formatCurrency(shortPnl)}
            </div>
            <p className="text-xs text-muted-foreground">{shortPositions.length} short positions</p>
          </CardContent>
        </Card>
        <Card>
          <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
            <CardTitle className="text-sm font-medium">Best Asset</CardTitle>
            <PieChart className="h-4 w-4 text-muted-foreground" />
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold">{topAsset?.asset || 'N/A'}</div>
            <p className="text-xs text-muted-foreground">
              {topAsset ? formatCurrency(topAsset.usdValue || 0) : 'No data'}
            </p>
          </CardContent>
        </Card>
      </div>

      <div className="grid gap-6 lg:grid-cols-2">
        <Card>
          <CardHeader>
            <CardTitle className="flex items-center gap-2">
              <BarChart3 className="h-5 w-5" />
              Position Breakdown
            </CardTitle>
          </CardHeader>
          <CardContent>
            {positions.length > 0 ? (
              <div className="space-y-2">
                {positions.map((p) => (
                  <div key={`${p.symbol}-${p.side}`} className="flex items-center justify-between p-3 rounded-lg bg-muted/50">
                    <div className="flex items-center gap-3">
                      <span className="font-mono font-medium">{p.symbol}</span>
                      <span className={cn('text-xs px-1.5 py-0.5 rounded font-medium', p.side === 'long' ? 'bg-green-100 text-green-700 dark:bg-green-900/30 dark:text-green-400' : 'bg-red-100 text-red-700 dark:bg-red-900/30 dark:text-red-400')}>
                        {p.side.toUpperCase()}
                      </span>
                    </div>
                    <div className="text-right">
                      <p className={cn('font-mono text-sm font-medium', getPnlColor(p.pnl))}>
                        {formatCurrency(p.pnl)}
                      </p>
                      <p className="text-xs text-muted-foreground">{formatPercent(p.pnlPercent)}</p>
                    </div>
                  </div>
                ))}
              </div>
            ) : (
              <div className="py-8 text-center text-muted-foreground">
                <BarChart3 className="mx-auto h-8 w-8 mb-2 opacity-50" />
                <p>No positions to analyze</p>
              </div>
            )}
          </CardContent>
        </Card>

        <Card>
          <CardHeader>
            <CardTitle className="flex items-center gap-2">
              <Activity className="h-5 w-5" />
              Portfolio Distribution
            </CardTitle>
          </CardHeader>
          <CardContent>
            {balances.filter((b) => b.total > 0).length > 0 ? (
              <div className="space-y-2">
                {balances
                  .filter((b) => b.total > 0)
                  .sort((a, b) => (b.usdValue || 0) - (a.usdValue || 0))
                  .map((b) => {
                    const pct = totalValue > 0 ? ((b.usdValue || 0) / totalValue) * 100 : 0;
                    return (
                      <div key={b.asset} className="space-y-1">
                        <div className="flex justify-between text-sm">
                          <span className="font-medium">{b.asset}</span>
                          <span className="text-muted-foreground">{formatCurrency(b.usdValue || 0)} ({pct.toFixed(1)}%)</span>
                        </div>
                        <div className="h-1.5 rounded-full bg-muted overflow-hidden">
                          <div
                            className="h-full rounded-full bg-primary transition-all"
                            style={{ width: `${Math.max(pct, 0.5)}%` }}
                          />
                        </div>
                      </div>
                    );
                  })}
              </div>
            ) : (
              <div className="py-8 text-center text-muted-foreground">
                <PieChart className="mx-auto h-8 w-8 mb-2 opacity-50" />
                <p>No portfolio data available</p>
              </div>
            )}
          </CardContent>
        </Card>
      </div>
    </div>
  );
}
