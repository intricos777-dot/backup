// Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
import { TokenInfoCard } from '../components/burn/TokenInfoCard';
import { MiningInterface } from '../components/burn/MiningInterface';
import { TransactionHistory } from '../components/burn/TransactionHistory';
import { Card, CardContent, CardHeader, CardTitle } from '../components/ui/Card';
import { Tabs, TabsContent, TabsList, TabsTrigger } from '../components/ui/Tabs';
import { Coins, Flame, History, ExternalLink } from 'lucide-react';
import { cn } from '../lib/utils';

const BURN_CATEGORY = import.meta.env.VITE_BURN_CATEGORY || '(not set)';
const CONTRACT_ADDRESS = import.meta.env.VITE_CONTRACT_ADDRESS || '';
const NETWORK = import.meta.env.VITE_BURN_NETWORK || 'chipnet';

export function BurnTokenDashboard() {
  return (
    <div className="space-y-6">
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4">
        <div>
          <h1 className="text-3xl font-bold tracking-tight flex items-center gap-2">
            <Coins className="h-8 w-8 text-burn-500" />
            BURN Token
          </h1>
          <p className="text-muted-foreground">Proof-of-Burn mineable token on Bitcoin Cash</p>
        </div>
        <div className="flex items-center gap-2">
          <span className={cn('px-2 py-1 rounded text-xs font-medium', NETWORK === 'mainnet' ? 'bg-green-100 text-green-700' : 'bg-orange-100 text-orange-700')}>
            {NETWORK}
          </span>
          <a
            href="https://explorer.bitcoin.com/bch"
            target="_blank"
            rel="noopener noreferrer"
            className="text-sm text-primary hover:underline flex items-center gap-1"
          >
            <ExternalLink className="h-4 w-4" />
            Explorer
          </a>
        </div>
      </div>

      <TokenInfoCard
        name="BURN"
        ticker="BURN"
        category={BURN_CATEGORY}
        network={NETWORK}
        mintRate={2857}
        targetPrice={0.01}
        standard="CashTokens (CHIP-2)"
        supply="Infinite (mineable)"
        contractAddress={CONTRACT_ADDRESS || undefined}
      />

      <Tabs defaultValue="overview" className="space-y-4">
        <TabsList>
          <TabsTrigger value="overview" className="flex items-center gap-2">
            <Coins className="h-4 w-4" />
            Overview
          </TabsTrigger>
          <TabsTrigger value="mine" className="flex items-center gap-2">
            <Flame className="h-4 w-4" />
            Mine
          </TabsTrigger>
          <TabsTrigger value="history" className="flex items-center gap-2">
            <History className="h-4 w-4" />
            History
          </TabsTrigger>
        </TabsList>

        <TabsContent value="overview">
          <div className="grid gap-6 lg:grid-cols-2">
            <Card>
              <CardHeader>
                <CardTitle className="flex items-center gap-2">
                  <Flame className="h-5 w-5 text-burn-500" />
                  How It Works
                </CardTitle>
              </CardHeader>
              <CardContent className="space-y-4">
                <div className="space-y-3">
                  <h4 className="font-medium">Proof-of-Burn Mining</h4>
                  <p className="text-sm text-muted-foreground">
                    Burn BCH by sending it to an OP_RETURN output with the "BURN" prefix.
                    The BurnMint contract verifies the burn and mints new BURN tokens at a fixed rate.
                  </p>
                </div>
                <div className="rounded-lg bg-muted/50 p-4 space-y-2 text-sm">
                  <div className="flex justify-between">
                    <span className="text-muted-foreground">Burn Rate</span>
                    <span className="font-mono font-medium">2,857 BURN per satoshi</span>
                  </div>
                  <div className="flex justify-between">
                    <span className="text-muted-foreground">Target Price</span>
                    <span className="font-mono font-medium">$0.01 per BURN</span>
                  </div>
                  <div className="flex justify-between">
                    <span className="text-muted-foreground">Token Standard</span>
                    <span className="font-medium">CashTokens (CHIP-2)</span>
                  </div>
                </div>
                <div className="space-y-2 text-sm">
                  <code className="font-mono bg-background border rounded px-2 py-1 block">
                    OP_RETURN "BURN" &lt;amount_in_satoshis&gt;
                  </code>
                  <p className="text-muted-foreground">
                    The contract enforces: burn amount × 2,857 = minted tokens
                  </p>
                </div>
              </CardContent>
            </Card>

            <Card>
              <CardHeader>
                <CardTitle className="flex items-center gap-2">
                  <Coins className="h-5 w-5" />
                  Contract Details
                </CardTitle>
              </CardHeader>
              <CardContent className="space-y-4">
                <div className="space-y-3">
                  <div>
                    <p className="text-sm text-muted-foreground">Contract Type</p>
                    <p className="font-medium">BurnMint (CashScript)</p>
                  </div>
                  <div>
                    <p className="text-sm text-muted-foreground">Mint Baton</p>
                    <p className="font-mono text-sm">Held by contract, returned on each mint</p>
                  </div>
                  <div>
                    <p className="text-sm text-muted-foreground">Verification</p>
                    <p className="font-mono text-sm">OP_RETURN + same bytecode on output[0]</p>
                  </div>
                </div>
                <div className="rounded-lg border p-4 bg-muted/50">
                  <p className="text-sm text-muted-foreground mb-2">Deploy Commands</p>
                  <div className="space-y-1 font-mono text-sm">
                    <code className="block bg-background border rounded px-2 py-1">
                      npx tsx scripts/deploy.ts
                    </code>
                    <code className="block bg-background border rounded px-2 py-1">
                      npx tsx scripts/mint.ts 0.001
                    </code>
                    <code className="block bg-background border rounded px-2 py-1">
                      npx tsx scripts/tokenInfo.ts
                    </code>
                  </div>
                </div>
              </CardContent>
            </Card>
          </div>
        </TabsContent>

        <TabsContent value="mine">
          <div className="grid gap-6 lg:grid-cols-3">
            <div className="lg:col-span-2">
              <MiningInterface
                category={BURN_CATEGORY !== '(not set)' ? BURN_CATEGORY : undefined}
                contractAddress={CONTRACT_ADDRESS || undefined}
                network={NETWORK}
              />
            </div>
            <div>
              <Card>
                <CardHeader>
                  <CardTitle className="flex items-center gap-2">
                    <Flame className="h-5 w-5 text-burn-500" />
                    Mining Calculator
                  </CardTitle>
                </CardHeader>
                <CardContent className="space-y-4">
                  <div className="space-y-3">
                    <label className="flex flex-col gap-1 text-sm">
                      <span className="text-muted-foreground">BCH to Burn</span>
                      <input
                        type="number"
                        step="0.0001"
                        min="0.0001"
                        defaultValue="0.001"
                        className="font-mono px-3 py-2 border rounded bg-background"
                        onChange={(e) => document.dispatchEvent(new CustomEvent('burn-calc', { detail: parseFloat(e.target.value) }))}
                      />
                    </label>
                    <div className="rounded-lg bg-muted/50 p-4 space-y-2">
                      <div className="flex justify-between text-sm">
                        <span className="text-muted-foreground">Satoshis Burned</span>
                        <span className="font-mono font-medium" id="calc-sats">100,000 sat</span>
                      </div>
                      <div className="flex justify-between text-sm">
                        <span className="text-muted-foreground">BURN Minted</span>
                        <span className="font-mono font-medium text-burn-600 dark:text-burn-400" id="calc-burn">285,700,000 BURN</span>
                      </div>
                      <div className="flex justify-between text-sm border-t pt-2">
                        <span className="text-muted-foreground">Est. Value @ $0.01</span>
                        <span className="font-mono font-medium">$2,857.00</span>
                      </div>
                    </div>
                  </div>
                  <div className="rounded-lg border p-4 bg-burn-50 dark:bg-burn-900/20">
                    <p className="text-sm text-burn-800 dark:text-burn-200">
                      <strong>Note:</strong> Actual minting requires the deployed contract and mint baton.
                      The calculator shows theoretical maximum.
                    </p>
                  </div>
                </CardContent>
              </Card>

              <Card>
                <CardHeader>
                  <CardTitle>Requirements</CardTitle>
                </CardHeader>
                <CardContent className="space-y-2 text-sm">
                  <div className="flex items-center gap-2 text-muted-foreground">
                    <span className="text-green-500">✓</span> BCH wallet with balance
                  </div>
                  <div className="flex items-center gap-2 text-muted-foreground">
                    <span className="text-green-500">✓</span> Deployed BurnMint contract
                  </div>
                  <div className="flex items-center gap-2 text-muted-foreground">
                    <span className="text-green-500">✓</span> Mint baton in contract
                  </div>
                  <div className="flex items-center gap-2 text-muted-foreground">
                    <span className="text-green-500">✓</span> BURN_CATEGORY env var set
                  </div>
                  <div className="flex items-center gap-2 text-muted-foreground">
                    <span className="text-green-500">✓</span> CONTRACT_ADDRESS env var set
                  </div>
                </CardContent>
              </Card>
            </div>
          </div>
        </TabsContent>

        <TabsContent value="history">
          <TransactionHistory />
        </TabsContent>
      </Tabs>
    </div>
  );
}