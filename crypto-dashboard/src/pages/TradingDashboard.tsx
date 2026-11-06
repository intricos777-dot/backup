// Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
import { useBotStatus, usePositions } from '../hooks/useApi';
import { BalanceCard } from '../components/trading/BalanceCard';
import { PositionCard } from '../components/trading/PositionCard';
import { OrderForm } from '../components/trading/OrderForm';
import { SweepButton } from '../components/trading/SweepButton';
import { Card, CardContent, CardHeader, CardTitle } from '../components/ui/Card';
import { Badge } from '../components/ui/Badge';
import { Tabs, TabsContent, TabsList, TabsTrigger } from '../components/ui/Tabs';
import { formatCurrency, formatPercent, getPnlColor, cn } from '../lib/utils';
import { RefreshCw, TrendingUp, DollarSign, Wallet, Zap } from 'lucide-react';

export function TradingDashboard() {
  const { data: botStatus, isLoading: statusLoading, refetch: refetchStatus } = useBotStatus();
  const { data: positionsData, isLoading: positionsLoading } = usePositions();

  const balances = botStatus?.balances || [];
  const positions = positionsData?.positions || [];

  const totalValue = balances.reduce((sum, b) => sum + (b.usdValue || 0), 0);
  const totalPnl = positions.reduce((sum, p) => sum + p.pnl, 0);
  const totalPnlPercent = positions.length > 0
    ? positions.reduce((sum, p) => sum + p.pnlPercent, 0) / positions.length
    : 0;

  return (
    <div className="space-y-6">
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4">
        <div>
          <h1 className="text-3xl font-bold tracking-tight">Trading Bot</h1>
          <p className="text-muted-foreground">Monitor and manage your grid trading strategies</p>
        </div>
        <div className="flex items-center gap-3">
          <Badge variant={botStatus?.status === 'running' ? 'success' : 'destructive'} className="gap-1">
            {botStatus?.status === 'running' && <span className="relative flex h-2 w-2"><span className="animate-ping absolute inline-flex h-full w-full rounded-full bg-green-400 opacity-75"></span><span className="relative inline-flex rounded-full h-2 w-2 bg-green-500"></span></span>}
            <TrendingUp className="h-4 w-4" />
            {botStatus?.status || 'Unknown'}
          </Badge>
          <button onClick={() => refetchStatus()} className="p-2 rounded-lg hover:bg-accent transition-colors" aria-label="Refresh">
            <RefreshCw className="h-5 w-5" />
          </button>
        </div>
      </div>

      <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-4">
        <Card>
          <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
            <CardTitle className="text-sm font-medium">Total Portfolio</CardTitle>
            <DollarSign className="h-4 w-4 text-muted-foreground" />
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold">{formatCurrency(totalValue)}</div>
            <p className="text-xs text-muted-foreground">{balances.length} assets</p>
          </CardContent>
        </Card>
        <Card>
          <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
            <CardTitle className="text-sm font-medium">Total P&L</CardTitle>
            <TrendingUp className="h-4 w-4 text-muted-foreground" />
          </CardHeader>
          <CardContent>
            <div className={cn('text-2xl font-bold', getPnlColor(totalPnl))}>
              {formatCurrency(totalPnl)}
            </div>
            <p className={cn('text-xs', getPnlColor(totalPnl))}>
              {formatPercent(totalPnlPercent)} avg
            </p>
          </CardContent>
        </Card>
        <Card>
          <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
            <CardTitle className="text-sm font-medium">Open Positions</CardTitle>
            <Zap className="h-4 w-4 text-muted-foreground" />
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold">{positions.length}</div>
            <p className="text-xs text-muted-foreground">Active grid orders</p>
          </CardContent>
        </Card>
        <Card>
          <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
            <CardTitle className="text-sm font-medium">Exchange</CardTitle>
            <Wallet className="h-4 w-4 text-muted-foreground" />
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold capitalize">{botStatus?.exchange || 'Unknown'}</div>
            <p className="text-xs text-muted-foreground">
              {botStatus?.coinbaseConfigured ? 'Coinbase: Connected' : 'Coinbase: Not Configured'}
            </p>
          </CardContent>
        </Card>
      </div>

      <div className="grid gap-6 lg:grid-cols-3">
        <div className="lg:col-span-2 space-y-6">
          <Tabs defaultValue="positions" className="space-y-4">
            <TabsList>
              <TabsTrigger value="positions">Positions ({positions.length})</TabsTrigger>
              <TabsTrigger value="orders">Order History</TabsTrigger>
              <TabsTrigger value="balances">Balances</TabsTrigger>
            </TabsList>

            <TabsContent value="positions">
              {positionsLoading ? (
                <div className="space-y-4">
                  {[1, 2, 3].map((i) => (
                    <div key={i} className="rounded-lg border bg-card p-4 animate-pulse">
                      <div className="h-4 bg-muted rounded w-1/4 mb-3"></div>
                      <div className="grid grid-cols-3 gap-4">
                        <div className="h-4 bg-muted rounded"></div>
                        <div className="h-4 bg-muted rounded"></div>
                        <div className="h-4 bg-muted rounded"></div>
                      </div>
                    </div>
                  ))}
                </div>
              ) : positions.length > 0 ? (
                <div className="space-y-4">
                  {positions.map((position) => (
                    <PositionCard key={`${position.symbol}-${position.side}`} {...position} />
                  ))}
                </div>
              ) : (
                <div className="rounded-lg border bg-card p-8 text-center">
                  <TrendingUp className="mx-auto h-12 w-12 text-muted-foreground/50 mb-4" />
                  <h3 className="text-lg font-medium mb-2">No Open Positions</h3>
                  <p className="text-muted-foreground mb-4">Grid strategy will create positions when signals trigger</p>
                  <OrderForm defaultSymbol="BTC-USDT" />
                </div>
              )}
            </TabsContent>

            <TabsContent value="orders">
              <div className="rounded-lg border bg-card p-4">
                <p className="text-muted-foreground text-center py-8">Order history coming soon</p>
              </div>
            </TabsContent>

            <TabsContent value="balances">
              {statusLoading ? (
                <div className="space-y-4">
                  {[1, 2, 3, 4].map((i) => (
                    <div key={i} className="rounded-lg border bg-card p-4 animate-pulse">
                      <div className="h-4 bg-muted rounded w-1/4 mb-3"></div>
                      <div className="grid grid-cols-3 gap-4">
                        <div className="h-4 bg-muted rounded"></div>
                        <div className="h-4 bg-muted rounded"></div>
                        <div className="h-4 bg-muted rounded"></div>
                      </div>
                    </div>
                  ))}
                </div>
              ) : (
                <div className="grid gap-4 sm:grid-cols-2">
                  {balances
                    .filter((b) => b.total > 0)
                    .map((balance) => (
                      <BalanceCard
                        key={balance.asset}
                        asset={balance.asset}
                        free={balance.free}
                        locked={balance.locked}
                        total={balance.total}
                        usdValue={balance.usdValue}
                      />
                    ))}
                  {balances.filter((b) => b.total > 0).length === 0 && (
                    <div className="col-span-2 rounded-lg border bg-card p-8 text-center">
                      <Wallet className="mx-auto h-12 w-12 text-muted-foreground/50 mb-4" />
                      <h3 className="text-lg font-medium mb-2">No Balances</h3>
                      <p className="text-muted-foreground">Connect your exchange to see balances</p>
                    </div>
                  )}
                </div>
              )}
            </TabsContent>
          </Tabs>
        </div>

        <div className="space-y-6">
          <Card>
            <CardHeader>
              <CardTitle>Quick Trade</CardTitle>
            </CardHeader>
            <CardContent>
              <OrderForm />
            </CardContent>
          </Card>

          <Card>
            <CardHeader>
              <CardTitle>Profit Sweep</CardTitle>
            </CardHeader>
            <CardContent className="space-y-4">
              <div className="rounded-lg bg-muted/50 p-3">
                <p className="text-sm text-muted-foreground mb-2">
                  Send accumulated profits from exchange to Coinbase wallet
                </p>
                <div className="flex items-center justify-between text-sm">
                  <span className="text-muted-foreground">Destination</span>
                  <span className="font-medium">intricos73@gmail.com</span>
                </div>
              </div>
              <SweepButton asset="USDT" className="w-full" />
              <p className="text-xs text-muted-foreground text-center">
                Minimum threshold: $10 USDT equivalent
              </p>
            </CardContent>
          </Card>

          <Card>
            <CardHeader>
              <CardTitle>Bot Config</CardTitle>
            </CardHeader>
            <CardContent className="space-y-3 text-sm">
              <div className="flex justify-between">
                <span className="text-muted-foreground">Trading Pairs</span>
                <span className="font-medium">BTC-USDT, ETH-USDT, SOL-USDT</span>
              </div>
              <div className="flex justify-between">
                <span className="text-muted-foreground">Grid Levels</span>
                <span className="font-medium">10</span>
              </div>
              <div className="flex justify-between">
                <span className="text-muted-foreground">Grid Spread</span>
                <span className="font-medium">0.5%</span>
              </div>
              <div className="flex justify-between">
                <span className="text-muted-foreground">Max Position</span>
                <span className="font-medium">$500 USDT</span>
              </div>
              <div className="flex justify-between">
                <span className="text-muted-foreground">Profit Threshold</span>
                <span className="font-medium">$10 USDT</span>
              </div>
              <div className="flex justify-between">
                <span className="text-muted-foreground">Cycle Interval</span>
                <span className="font-medium">5 minutes</span>
              </div>
            </CardContent>
          </Card>
        </div>
      </div>
    </div>
  );
}