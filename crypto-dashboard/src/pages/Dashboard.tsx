// Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
import { useQuery } from '@tanstack/react-query';
import { getAssets, type MarketAsset } from '../lib/api';
import { Card, CardContent, CardHeader, CardTitle } from '../components/ui/Card';
import { formatCurrency, formatPercent, getPnlColor, cn } from '../lib/utils';
import { TrendingUp, ArrowUpRight, ArrowDownRight } from 'lucide-react';

export function Dashboard() {
  const { data, isLoading, error } = useQuery({
    queryKey: ['marketAssets'],
    queryFn: () => getAssets(),
    refetchInterval: 30_000,
    staleTime: 20_000,
  });

  const assets: MarketAsset[] = data ?? [];

  const totalMarketCap = assets.reduce((sum, a) => sum + Number(a.marketCapUsd || 0), 0);
  const topAssets = assets.slice(0, 12);
  const gainers = [...assets]
    .sort((a, b) => Number(b.changePercent24Hr) - Number(a.changePercent24Hr))
    .slice(0, 5);
  const losers = [...assets]
    .sort((a, b) => Number(a.changePercent24Hr) - Number(b.changePercent24Hr))
    .slice(0, 5);

  return (
    <div className="space-y-6">
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4">
        <div>
          <h1 className="text-3xl font-bold tracking-tight">Crypto Dashboard</h1>
          <p className="text-muted-foreground">Market overview powered by CoinCap</p>
        </div>
        <div className="flex items-center gap-2">
          <span className="text-xs text-muted-foreground">Live</span>
          <span className="relative flex h-3 w-3">
            <span className="animate-ping absolute inline-flex h-full w-full rounded-full bg-green-400 opacity-75" />
            <span className="relative inline-flex rounded-full h-3 w-3 bg-green-500" />
          </span>
        </div>
      </div>

      <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-4">
        <Card>
          <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
            <CardTitle className="text-sm font-medium">Assets Tracked</CardTitle>
            <TrendingUp className="h-4 w-4 text-muted-foreground" />
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold">{assets.length.toLocaleString()}</div>
            <p className="text-xs text-muted-foreground">Updated from CoinCap</p>
          </CardContent>
        </Card>
        <Card>
          <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
            <CardTitle className="text-sm font-medium">Tracked Market Cap</CardTitle>
            <TrendingUp className="h-4 w-4 text-muted-foreground" />
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold">{formatCurrency(totalMarketCap)}</div>
            <p className="text-xs text-muted-foreground">Top listed assets</p>
          </CardContent>
        </Card>
        <Card>
          <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
            <CardTitle className="text-sm font-medium">Top Gainer</CardTitle>
            <ArrowUpRight className="h-4 w-4 text-green-500" />
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold">
              {gainers[0] ? `${gainers[0].symbol.toUpperCase()}` : '—'}
            </div>
            <p className={cn('text-xs', getPnlColor(Number(gainers[0]?.changePercent24Hr ?? 0)))}>
              {gainers[0] ? formatPercent(Number(gainers[0].changePercent24Hr)) : '—'}
            </p>
          </CardContent>
        </Card>
        <Card>
          <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
            <CardTitle className="text-sm font-medium">Top Loser</CardTitle>
            <ArrowDownRight className="h-4 w-4 text-red-500" />
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold">
              {losers[0] ? `${losers[0].symbol.toUpperCase()}` : '—'}
            </div>
            <p className={cn('text-xs', getPnlColor(Number(losers[0]?.changePercent24Hr ?? 0)))}>
              {losers[0] ? formatPercent(Number(losers[0].changePercent24Hr)) : '—'}
            </p>
          </CardContent>
        </Card>
      </div>

      <Card>
        <CardHeader>
          <CardTitle className="text-lg">Top Assets</CardTitle>
        </CardHeader>
        <CardContent>
          {isLoading ? (
            <div className="space-y-3">
              {Array.from({ length: 6 }).map((_, i) => (
                <div key={i} className="h-14 bg-muted rounded animate-pulse" />
              ))}
            </div>
          ) : error ? (
            <div className="py-8 text-center text-muted-foreground">
              <p>Failed to load market data</p>
              <p className="text-xs mt-1">{(error as Error).message}</p>
            </div>
          ) : (
            <div className="overflow-x-auto">
              <table className="w-full text-left text-sm">
                <thead>
                  <tr className="border-b">
                    <th className="py-2 pr-3">#</th>
                    <th className="py-2 pr-3">Asset</th>
                    <th className="py-2 pr-3 text-right">Price</th>
                    <th className="py-2 pr-3 text-right">24h %</th>
                    <th className="py-2 pr-3 text-right hidden sm:table-cell">Market Cap</th>
                    <th className="py-2 text-right hidden sm:table-cell">Volume 24h</th>
                  </tr>
                </thead>
                <tbody>
                  {topAssets.map((a) => (
                    <tr key={a.id} className="border-b last:border-0">
                      <td className="py-2 pr-3 text-muted-foreground">{a.rank}</td>
                      <td className="py-2 pr-3">
                        <div className="font-medium">{a.name}</div>
                        <div className="text-xs text-muted-foreground">{a.symbol.toUpperCase()}</div>
                      </td>
                      <td className="py-2 pr-3 text-right font-mono">{formatCurrency(Number(a.priceUsd))}</td>
                      <td className={cn('py-2 pr-3 text-right font-mono', getPnlColor(Number(a.changePercent24Hr)))}>
                        {formatPercent(Number(a.changePercent24Hr))}
                      </td>
                      <td className="py-2 pr-3 text-right font-mono hidden sm:table-cell">
                        {formatCurrency(Number(a.marketCapUsd))}
                      </td>
                      <td className="py-2 text-right font-mono hidden sm:table-cell">
                        {formatCurrency(Number(a.volumeUsd24Hr))}
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
        </CardContent>
      </Card>
    </div>
  );
}
