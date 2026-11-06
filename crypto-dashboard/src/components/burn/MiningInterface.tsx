// Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
import { useState } from 'react';
import { formatNumber } from '../../lib/utils';
import { Button } from '../ui/Button';
import { Input } from '../ui/Input';
import { Loader2, Flame, AlertCircle, CheckCircle, Copy, Hash, ExternalLink } from 'lucide-react';

interface MiningInterfaceProps {
  category?: string;
  contractAddress?: string;
  network?: string;
}

export function MiningInterface({ category, contractAddress, network = 'chipnet' }: MiningInterfaceProps) {
  const [amount, setAmount] = useState('0.001');
  const [privateKey, setPrivateKey] = useState('');
  const [txid, setTxid] = useState<string | null>(null);
  const [error, setError] = useState('');
  const [success, setSuccess] = useState('');
  const [isPending, setIsPending] = useState(false);
  const [minted, setMinted] = useState<string | null>(null);

  const isConfigured = category && category !== '(not set)' && contractAddress;

  const handleMint = async () => {
    if (!isConfigured) {
      setError('Token not deployed. Please deploy first.');
      return;
    }

    if (!privateKey) {
      setError('Please enter your BCH private key');
      return;
    }

    const bchAmount = parseFloat(amount);
    if (isNaN(bchAmount) || bchAmount <= 0) {
      setError('Please enter a valid BCH amount');
      return;
    }

    setIsPending(true);
    setError('');
    setSuccess('');

    try {
      const response = await fetch('/api/burn/mint', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          amountBCH: bchAmount,
          privateKey,
          burnCategory: category,
          contractAddress,
          network,
        }),
      });

      const result = await response.json();

      if (result.success) {
        setTxid(result.txid);
        setMinted(result.minted);
        setSuccess(`Successfully minted ${formatNumber(parseFloat(result.minted || '0'))} BURN!`);
      } else {
        setError(result.error || 'Minting failed');
      }
    } catch (err) {
      setError('Network error. Is the API server running?');
    } finally {
      setIsPending(false);
    }
  };

  const copyToClipboard = (text: string, label: string) => {
    navigator.clipboard.writeText(text);
    setSuccess(`${label} copied to clipboard!`);
    setTimeout(() => setSuccess(''), 3000);
  };

  const estimatedBurn = amount && category ? parseFloat(amount) * 100_000_000 * 2857 : 0;

  return (
    <div className="rounded-lg border bg-card p-6">
      <h3 className="text-lg font-semibold mb-6 flex items-center gap-2">
        <Flame className="h-5 w-5 text-burn-500" />
        Mine BURN (Proof-of-Burn)
      </h3>

      {!isConfigured ? (
        <div className="space-y-4 text-center py-8">
          <Hash className="mx-auto h-12 w-12 text-muted-foreground/50 mb-4" />
          <h4 className="text-lg font-medium">Configure to Mine</h4>
          <p className="text-muted-foreground mb-4">
            Set environment variables to enable mining:
          </p>
          <div className="space-y-2 text-left max-w-md mx-auto">
            <code className="font-mono text-sm bg-background border rounded px-3 py-1 block">
              export BURN_CATEGORY=&lt;category_id&gt;
            </code>
            <code className="font-mono text-sm bg-background border rounded px-3 py-1 block">
              export CONTRACT_ADDRESS=&lt;address&gt;
            </code>
            <code className="font-mono text-sm bg-background border rounded px-3 py-1 block">
              export PRIVATE_KEY=&lt;64_hex_key&gt;
            </code>
          </div>
        </div>
      ) : (
        <div className="space-y-4">
          <div className="rounded-lg bg-muted/50 p-4">
            <div className="grid gap-2 sm:grid-cols-3 text-sm">
              <div>
                <p className="text-muted-foreground">Estimated Mint</p>
                <p className="font-mono font-medium text-burn-600 dark:text-burn-400">
                  {formatNumber(estimatedBurn)} BURN
                </p>
              </div>
              <div>
                <p className="text-muted-foreground">BCH to Burn</p>
                <p className="font-mono font-medium">{amount} BCH</p>
              </div>
              <div>
                <p className="text-muted-foreground">Rate</p>
                <p className="font-mono font-medium">2,857 BURN/sat</p>
              </div>
            </div>
          </div>

          <Input
            label="BCH Amount to Burn"
            type="number"
            step="0.0001"
            min="0.0001"
            value={amount}
            onChange={(e) => setAmount(e.target.value)}
            placeholder="0.001"
            disabled={isPending}
          />

          <Input
            label="BCH Private Key (64 hex chars)"
            type="password"
            value={privateKey}
            onChange={(e) => setPrivateKey(e.target.value)}
            placeholder="your_private_key_here"
            disabled={isPending}
            error={!privateKey && isPending ? 'Required' : undefined}
          />

          <div className="flex gap-2">
            <Button
              onClick={handleMint}
              disabled={isPending}
              className="flex-1"
              size="lg"
            >
              {isPending ? (
                <>
                  <Loader2 className="mr-2 h-4 w-4 animate-spin" />
                  Mining...
                </>
              ) : (
                <>
                  <Flame className="mr-2 h-4 w-4" />
                  Burn BCH &amp; Mint BURN
                </>
              )}
            </Button>
            <Button
              variant="outline"
              onClick={() => copyToClipboard(`npx tsx scripts/mint.ts ${amount}`, 'Command')}
              disabled={isPending}
            >
              <Copy className="h-4 w-4" />
            </Button>
          </div>

          {error && (
            <div className="rounded-lg bg-red-50 dark:bg-red-900/20 border border-red-200 dark:border-red-800 p-3 flex items-center gap-2">
              <AlertCircle className="h-5 w-5 text-red-500" />
              <p className="text-sm text-red-700 dark:text-red-300">{error}</p>
            </div>
          )}

          {success && (
            <div className="rounded-lg bg-green-50 dark:bg-green-900/20 border border-green-200 dark:border-green-800 p-3 flex items-center gap-2">
              <CheckCircle className="h-5 w-5 text-green-500" />
              <p className="text-sm text-green-700 dark:text-green-300">{success}</p>
            </div>
          )}

          {txid && (
            <div className="rounded-lg border bg-muted/50 p-4 space-y-2">
              <div className="flex items-center justify-between">
                <p className="font-medium">Transaction Confirmed</p>
                <Button
                  variant="ghost"
                  size="icon"
                  onClick={() => copyToClipboard(txid, 'TXID')}
                >
                  <Copy className="h-4 w-4" />
                </Button>
              </div>
              <div className="font-mono text-sm break-all">{txid}</div>
              {minted && (
                <p className="text-sm text-burn-600 dark:text-burn-400 font-medium">
                  Minted: {formatNumber(parseFloat(minted))} BURN
                </p>
              )}
              <a
                href={`https://explorer.bitcoin.com/bch/tx/${txid}`}
                target="_blank"
                rel="noopener noreferrer"
                className="text-sm text-primary hover:underline flex items-center gap-1"
              >
                <ExternalLink className="h-3 w-3" />
                View on Explorer
              </a>
            </div>
          )}
        </div>
      )}
    </div>
  );
}