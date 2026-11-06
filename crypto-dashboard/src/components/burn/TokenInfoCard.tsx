// Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
import { formatCurrency, formatNumber } from '../../lib/utils';
import { Coins, Network, Settings, Target, Infinity, FileText, ExternalLink } from 'lucide-react';

interface TokenInfoCardProps {
  name: string;
  ticker: string;
  category: string;
  network: string;
  mintRate: number;
  targetPrice: number;
  standard: string;
  supply: string;
  contractAddress?: string;
}

export function TokenInfoCard({ name, ticker, category, network, mintRate, targetPrice, standard, supply, contractAddress }: TokenInfoCardProps) {
  const isConfigured = category && category !== '(not set)';

  return (
    <div className="rounded-lg border bg-card">
      <div className="p-6 border-b border-border">
        <div className="flex items-center justify-between">
          <div className="flex items-center gap-4">
            <div className="h-16 w-16 rounded-xl bg-gradient-to-br from-burn-500 to-burn-600 flex items-center justify-center">
              <Coins className="h-8 w-8 text-white" />
            </div>
            <div>
              <h2 className="text-2xl font-bold">{name} <span className="text-muted-foreground font-normal">({ticker})</span></h2>
              <p className="text-muted-foreground">{standard}</p>
            </div>
          </div>
          {contractAddress && (
            <a
              href={`https://explorer.bitcoin.com/bch/address/${contractAddress}`}
              target="_blank"
              rel="noopener noreferrer"
              className="text-sm text-primary hover:underline flex items-center gap-1"
            >
              <ExternalLink className="h-4 w-4" />
              View on Explorer
            </a>
          )}
        </div>
      </div>

      <div className="p-6 grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
        <div className="rounded-lg bg-muted/50 p-4">
          <Network className="h-5 w-5 text-muted-foreground mb-2" />
          <p className="text-sm text-muted-foreground">Network</p>
          <p className="font-mono text-lg capitalize">{network}</p>
        </div>
        <div className="rounded-lg bg-muted/50 p-4">
          <Settings className="h-5 w-5 text-muted-foreground mb-2" />
          <p className="text-sm text-muted-foreground">Mint Rate</p>
          <p className="font-mono text-lg">{formatNumber(mintRate)} BURN/sat</p>
        </div>
        <div className="rounded-lg bg-muted/50 p-4">
          <Target className="h-5 w-5 text-muted-foreground mb-2" />
          <p className="text-sm text-muted-foreground">Target Price</p>
          <p className="font-mono text-lg">{formatCurrency(targetPrice, 'USD', 4)}/BURN</p>
        </div>
        <div className="rounded-lg bg-muted/50 p-4">
          <Infinity className="h-5 w-5 text-muted-foreground mb-2" />
          <p className="text-sm text-muted-foreground">Supply</p>
          <p className="font-mono text-lg">{supply}</p>
        </div>
      </div>

      {isConfigured && (
        <div className="p-6 border-t border-border bg-muted/30">
          <div className="flex items-center justify-between mb-2">
            <p className="text-sm text-muted-foreground">Token Category ID</p>
            <span className="text-xs text-muted-foreground">Click to copy</span>
          </div>
          <div className="flex gap-2">
            <code className="flex-1 font-mono text-sm bg-background border rounded px-3 py-2 break-all">
              {category}
            </code>
          </div>
        </div>
      )}

      {!isConfigured && (
        <div className="p-6 border-t border-border">
          <div className="rounded-lg border-2 border-dashed border-burn-500/50 bg-burn-500/5 p-4">
            <FileText className="mx-auto h-10 w-10 text-burn-500 mb-3" />
            <h3 className="text-lg font-medium text-center mb-2">Token Not Deployed</h3>
            <p className="text-sm text-muted-foreground text-center mb-4">
              Deploy the BurnMint contract to generate a token category ID
            </p>
            <div className="text-center">
              <code className="font-mono text-sm bg-background border rounded px-3 py-1">
                npx tsx scripts/deploy.ts
              </code>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}