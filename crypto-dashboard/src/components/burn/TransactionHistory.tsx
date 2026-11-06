// Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
import { cn } from '../../lib/utils';
import { formatNumber, timeAgo } from '../../lib/utils';
import { Hash, ArrowUpRight, ArrowDownRight, ExternalLink } from 'lucide-react';

interface Transaction {
  txid: string;
  type: 'mint' | 'burn' | 'transfer';
  amount: string;
  tokenAmount?: string;
  timestamp: number;
  status: 'confirmed' | 'pending' | 'failed';
  blockHeight?: number;
}

const mockTransactions: Transaction[] = [
  {
    txid: 'a1b2c3d4e5f6789012345678901234567890abcdef1234567890abcdef123456',
    type: 'mint',
    amount: '0.001',
    tokenAmount: '285700000',
    timestamp: Date.now() - 3600000,
    status: 'confirmed',
    blockHeight: 850123,
  },
  {
    txid: 'b2c3d4e5f6789012345678901234567890abcdef1234567890abcdef123456789',
    type: 'mint',
    amount: '0.005',
    tokenAmount: '1428500000',
    timestamp: Date.now() - 86400000,
    status: 'confirmed',
    blockHeight: 850001,
  },
  {
    txid: 'c3d4e5f6789012345678901234567890abcdef1234567890abcdef1234567890abcdef',
    type: 'mint',
    amount: '0.0005',
    tokenAmount: '142850000',
    timestamp: Date.now() - 172800000,
    status: 'confirmed',
    blockHeight: 849890,
  },
];

export function TransactionHistory() {
  return (
    <div className="rounded-lg border bg-card">
      <div className="p-4 border-b border-border flex items-center justify-between">
        <h3 className="font-semibold flex items-center gap-2">
          <Hash className="h-5 w-5" />
          Recent Transactions
        </h3>
        <span className="text-sm text-muted-foreground">{mockTransactions.length} transactions</span>
      </div>

      <div className="divide-y divide-border">
        {mockTransactions.map((tx) => (
          <div key={tx.txid} className="p-4 hover:bg-muted/50 transition-colors">
            <div className="flex items-start justify-between gap-4">
              <div className="flex items-center gap-3 flex-1 min-w-0">
                <div className={cn('p-2 rounded-lg flex-shrink-0', tx.type === 'mint' ? 'bg-burn-100 dark:bg-burn-900/30' : 'bg-blue-100 dark:bg-blue-900/30')}>
                  {tx.type === 'mint' ? (
                    <ArrowUpRight className="h-5 w-5 text-burn-600 dark:text-burn-400" />
                  ) : tx.type === 'burn' ? (
                    <ArrowDownRight className="h-5 w-5 text-red-600 dark:text-red-400" />
                  ) : (
                    <Hash className="h-5 w-5 text-blue-600 dark:text-blue-400" />
                  )}
                </div>
                <div className="min-w-0">
                  <div className="flex items-center gap-2 flex-wrap">
                    <span className="font-mono text-sm truncate max-w-[200px]">{tx.txid.slice(0, 16)}...</span>
                    <span className={cn('text-xs font-medium px-2 py-0.5 rounded', tx.status === 'confirmed' ? 'bg-green-100 text-green-700 dark:bg-green-900/30 dark:text-green-400' : tx.status === 'pending' ? 'bg-yellow-100 text-yellow-700 dark:bg-yellow-900/30 dark:text-yellow-400' : 'bg-red-100 text-red-700 dark:bg-red-900/30 dark:text-red-400')}>
                      {tx.status}
                    </span>
                    <span className="text-xs px-2 py-0.5 rounded bg-muted text-muted-foreground capitalize">{tx.type}</span>
                  </div>
                  <p className="text-xs text-muted-foreground">{timeAgo(new Date(tx.timestamp))} • Block {tx.blockHeight?.toLocaleString()}</p>
                </div>
              </div>

              <div className="flex items-center gap-3 flex-shrink-0">
                <div className="text-right">
                  <p className="font-mono text-sm font-medium">
                    {tx.type === 'mint' ? '+' : tx.type === 'burn' ? '-' : ''}{formatNumber(parseFloat(tx.amount))} BCH
                  </p>
                  {tx.tokenAmount && (
                    <p className="font-mono text-sm text-burn-600 dark:text-burn-400">
                      {formatNumber(parseFloat(tx.tokenAmount))} BURN
                    </p>
                  )}
                </div>
                <a
                  href={`https://explorer.bitcoin.com/bch/tx/${tx.txid}`}
                  target="_blank"
                  rel="noopener noreferrer"
                  className="p-1 rounded hover:bg-accent transition-colors"
                  aria-label="View on explorer"
                >
                  <ExternalLink className="h-4 w-4 text-muted-foreground" />
                </a>
              </div>
            </div>
          </div>
        ))}
      </div>

      <div className="p-4 text-center">
        <button className="text-sm text-primary hover:underline">Load more</button>
      </div>
    </div>
  );
}