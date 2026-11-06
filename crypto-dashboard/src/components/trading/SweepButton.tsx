// Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
import { Button } from '../ui/Button';
import { useSweepProfits } from '../../hooks/useApi';
import { Loader2, Send, CheckCircle, AlertCircle } from 'lucide-react';

interface SweepButtonProps {
  asset?: string;
  className?: string;
}

export function SweepButton({ asset = 'USDT', className }: SweepButtonProps) {
  const { mutate: sweep, isPending, isSuccess, isError, error } = useSweepProfits();

  if (isSuccess) {
    return (
      <Button variant="secondary" className={className} disabled>
        <CheckCircle className="mr-2 h-4 w-4 text-green-500" />
        Swept Successfully
      </Button>
    );
  }

  if (isError) {
    return (
      <Button variant="destructive" className={className} onClick={() => sweep(asset)}>
        <AlertCircle className="mr-2 h-4 w-4" />
        Failed: {error?.message || 'Retry'}
      </Button>
    );
  }

  return (
    <Button
      variant="primary"
      className={className}
      onClick={() => sweep(asset)}
      disabled={isPending}
    >
      {isPending ? (
        <>
          <Loader2 className="mr-2 h-4 w-4 animate-spin" />
          Sweeping...
        </>
      ) : (
        <>
          <Send className="mr-2 h-4 w-4" />
          Sweep {asset} to Coinbase
        </>
      )}
    </Button>
  );
}