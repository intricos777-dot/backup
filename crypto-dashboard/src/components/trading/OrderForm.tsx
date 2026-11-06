// Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
import { useState } from 'react';
import { formatCurrency, formatNumber } from '../../lib/utils';
import { Button } from '../ui/Button';
import { Input } from '../ui/Input';
import { Select } from '../ui/Select';
import { useTicker } from '../../hooks/useApi';
import { usePlaceOrder } from '../../hooks/useApi';

interface OrderFormProps {
  defaultSymbol?: string;
}

export function OrderForm({ defaultSymbol = 'BTC-USDT' }: OrderFormProps) {
  const [symbol, setSymbol] = useState(defaultSymbol);
  const [side, setSide] = useState<'buy' | 'sell'>('buy');
  const [type, setType] = useState<'market' | 'limit'>('market');
  const [amount, setAmount] = useState('');
  const [price, setPrice] = useState('');
  const [quoteAmount, setQuoteAmount] = useState('');
  const [error, setError] = useState('');
  const [success, setSuccess] = useState('');

  const { data: ticker } = useTicker(symbol);
  const { mutate: placeOrder, isPending } = usePlaceOrder();

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    setError('');
    setSuccess('');

    const amt = parseFloat(amount);
    const prc = type === 'limit' ? parseFloat(price) : undefined;

    if (isNaN(amt) || amt <= 0) {
      setError('Please enter a valid amount');
      return;
    }

    if (type === 'limit' && (isNaN(prc!) || prc! <= 0)) {
      setError('Please enter a valid price for limit orders');
      return;
    }

    placeOrder(
      { symbol, side, type, amount: amt, price: prc },
      {
        onSuccess: (result) => {
          if (result.success) {
            setSuccess(`Order placed: ${result.order.id}`);
            setAmount('');
            setPrice('');
            setQuoteAmount('');
          } else {
            setError('Order failed');
          }
        },
        onError: (err: Error) => {
          setError(err.message || 'Order failed');
        },
      }
    );
  };

  const handleAmountChange = (value: string) => {
    setAmount(value);
    if (ticker?.last && value) {
      setQuoteAmount((parseFloat(value) * ticker.last).toFixed(2));
    } else {
      setQuoteAmount('');
    }
  };

  const handleQuoteChange = (value: string) => {
    setQuoteAmount(value);
    if (ticker?.last && value) {
      setAmount((parseFloat(value) / ticker.last).toFixed(6));
    } else {
      setAmount('');
    }
  };

  const handlePriceChange = (value: string) => {
    setPrice(value);
    if (amount && value) {
      setQuoteAmount((parseFloat(amount) * parseFloat(value)).toFixed(2));
    }
  };

  const availablePairs = [
    { value: 'BTC-USDT', label: 'BTC/USDT' },
    { value: 'ETH-USDT', label: 'ETH/USDT' },
    { value: 'SOL-USDT', label: 'SOL/USDT' },
    { value: 'RVN-USDT', label: 'RVN/USDT' },
    { value: 'LTC-USDT', label: 'LTC/USDT' },
    { value: 'DOGE-USDT', label: 'DOGE/USDT' },
  ];

  return (
    <div className="rounded-lg border bg-card p-4">
      <h3 className="text-lg font-semibold mb-4">Place Order</h3>
      
      <form onSubmit={handleSubmit} className="space-y-4">
        <div className="grid grid-cols-2 gap-4">
          <Select
            label="Pair"
            options={availablePairs}
            value={symbol}
            onChange={(e) => setSymbol(e.target.value)}
            placeholder="Select pair"
          />
          <div className="flex gap-2">
            <Button
              type="button"
              variant={side === 'buy' ? 'primary' : 'outline'}
              className="flex-1"
              onClick={() => setSide('buy')}
            >
              Buy
            </Button>
            <Button
              type="button"
              variant={side === 'sell' ? 'destructive' : 'outline'}
              className="flex-1"
              onClick={() => setSide('sell')}
            >
              Sell
            </Button>
          </div>
        </div>

        <div className="flex gap-2">
          <Button
            type="button"
            variant={type === 'market' ? 'primary' : 'outline'}
            className="flex-1"
            onClick={() => setType('market')}
          >
            Market
          </Button>
          <Button
            type="button"
            variant={type === 'limit' ? 'primary' : 'outline'}
            className="flex-1"
            onClick={() => setType('limit')}
          >
            Limit
          </Button>
        </div>

        <div className="grid grid-cols-2 gap-4">
          <Input
            label={type === 'market' ? 'Amount (Base)' : 'Amount'}
            type="number"
            step="any"
            value={amount}
            onChange={(e) => handleAmountChange(e.target.value)}
            placeholder="0.00"
          />
          <Input
            label="≈ Quote (USDT)"
            type="number"
            step="any"
            value={quoteAmount}
            onChange={(e) => handleQuoteChange(e.target.value)}
            placeholder="0.00"
            readOnly
          />
        </div>

        {type === 'limit' && (
          <div className="grid grid-cols-2 gap-4">
            <Input
              label="Limit Price"
              type="number"
              step="any"
              value={price}
              onChange={(e) => handlePriceChange(e.target.value)}
              placeholder={ticker?.last ? formatNumber(ticker.last) : '0.00'}
            />
            <Input
              label="≈ Total (USDT)"
              type="number"
              step="any"
              value={amount && price ? (parseFloat(amount) * parseFloat(price)).toFixed(2) : ''}
              placeholder="0.00"
              readOnly
            />
          </div>
        )}

        {ticker && (
          <div className="rounded bg-muted p-3 text-sm">
            <div className="flex justify-between">
              <span className="text-muted-foreground">Bid</span>
              <span className="font-mono">{formatCurrency(ticker.bid)}</span>
            </div>
            <div className="flex justify-between">
              <span className="text-muted-foreground">Ask</span>
              <span className="font-mono">{formatCurrency(ticker.ask)}</span>
            </div>
            <div className="flex justify-between">
              <span className="text-muted-foreground">Last</span>
              <span className="font-mono">{formatCurrency(ticker.last)}</span>
            </div>
            <div className="flex justify-between">
              <span className="text-muted-foreground">24h Vol</span>
              <span className="font-mono">{formatNumber(ticker.volume)}</span>
            </div>
          </div>
        )}

        {error && <div className="text-sm text-destructive">{error}</div>}
        {success && <div className="text-sm text-green-600 dark:text-green-400">{success}</div>}

        <Button type="submit" className="w-full" disabled={isPending} variant={side === 'buy' ? 'primary' : 'destructive'}>
          {side === 'buy' ? 'Buy' : 'Sell'} {symbol.split('-')[0]} {isPending ? '...' : ''}
        </Button>
      </form>
    </div>
  );
}