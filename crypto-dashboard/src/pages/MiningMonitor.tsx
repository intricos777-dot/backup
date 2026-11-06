// Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
import { useState, useEffect } from 'react';
import { Card, CardContent, CardHeader, CardTitle } from '../components/ui/Card';
import { Badge } from '../components/ui/Badge';
import { Loader2, Cpu, Zap, Wallet, AlertCircle, CheckCircle, XCircle, RefreshCw, Brain, Terminal } from 'lucide-react';
import { formatCurrency, cn } from '../lib/utils';

interface MinerStat {
  name: string;
  currency: string;
  wallet: string;
  pool: string;
  hashrate: string;
  shares_accepted: number;
  shares_rejected: number;
  uptime_start: number;
  last_block: string | null;
}

interface MiningStats {
  type: string;
  timestamp: string;
  miners: Record<string, MinerStat>;
}

interface LogEntry {
  role: string;
  content: string;
  source: string;
  timestamp: string;
  parsed?: MiningStats;
}

export function MiningMonitor() {
  const [logs, setLogs] = useState<LogEntry[]>([]);
  const [loading, setLoading] = useState(true);
  const [autoRefresh, setAutoRefresh] = useState(true);
  const [selectedLog, setSelectedLog] = useState<LogEntry | null>(null);

  const fetchLogs = async () => {
    try {
      const response = await fetch('http://localhost:4123/agent-message', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ role: 'system', content: 'get_logs', source: 'mining-monitor' })
      });
      
      if (response.ok) {
        const data = await response.json();
        if (data.logs) {
          const parsedLogs = data.logs.map((log: any) => {
            try {
              return {
                ...log,
                parsed: JSON.parse(log.content)
              };
            } catch {
              return log;
            }
          });
          setLogs(parsedLogs.reverse());
        }
      }
    } catch (error) {
      console.error('Failed to fetch logs:', error);
    } finally {
      setLoading(false);
    }
  };

  const fetchLatestStats = async (): Promise<MiningStats | null> => {
    try {
      const response = await fetch('http://localhost:4123/mining-stats');
      if (response.ok) {
        const data = await response.json();
        return data;
      }
    } catch (error) {
      console.error('Failed to fetch latest stats:', error);
    }
    return null;
  };

  const [latestStats, setLatestStats] = useState<MiningStats | null>(null);

  useEffect(() => {
    fetchLogs();
    fetchLatestStats().then(setLatestStats);
    
    if (autoRefresh) {
      const interval = setInterval(() => {
        fetchLogs();
        fetchLatestStats().then(setLatestStats);
      }, 10000);
      return () => clearInterval(interval);
    }
  }, [autoRefresh]);

  const formatUptime = (startTime: number) => {
    const uptime = Math.floor(Date.now() / 1000 - startTime);
    const hrs = Math.floor(uptime / 3600);
    const mins = Math.floor((uptime % 3600) / 60);
    const secs = uptime % 60;
    return `${hrs}h ${mins}m ${secs}s`;
  };

  const getStatusColor = (hashrate: string, sharesAccepted: number) => {
    if (hashrate === '0' || hashrate === '0 kh/s') return 'destructive';
    if (sharesAccepted > 0) return 'success';
    return 'warning';
  };

  const formatHashrate = (hr: string) => {
    if (hr === '0') return '0 H/s';
    if (hr.includes('kh/s') || hr.includes('MH/s') || hr.includes('GH/s')) return hr;
    return `${hr} H/s`;
  };

  const miners = latestStats?.miners || {};

  return (
    <div className="space-y-6">
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4">
        <div>
          <h1 className="text-3xl font-bold tracking-tight flex items-center gap-2">
            <Brain className="h-8 w-8 text-primary" />
            Mining Monitor
          </h1>
          <p className="text-muted-foreground">Real-time mining stats & block detection</p>
        </div>
        <div className="flex items-center gap-2">
          <Badge variant={autoRefresh ? 'success' : 'secondary'} className="gap-1">
            <Loader2 className={cn('h-3 w-3', autoRefresh && 'animate-spin')} />
            {autoRefresh ? 'Auto-refresh' : 'Paused'}
          </Badge>
          <button
            onClick={() => setAutoRefresh(!autoRefresh)}
            className="px-3 py-1 text-sm border rounded-md hover:bg-accent transition-colors"
          >
            {autoRefresh ? 'Pause' : 'Resume'}
          </button>
          <button
            onClick={() => { fetchLogs(); fetchLatestStats().then(setLatestStats); }}
            className="px-3 py-1 text-sm border rounded-md hover:bg-accent transition-colors"
          >
            <RefreshCw className="h-4 w-4 mr-1" /> Refresh
          </button>
        </div>
      </div>

      {/* Current Stats Cards */}
      <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-4">
        {Object.entries(miners).map(([key, miner]) => (
          <Card key={key} className="relative overflow-hidden">
            <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
              <CardTitle className="text-sm font-medium flex items-center gap-1">
                {miner.currency === 'RVN' ? <Zap className="h-4 w-4" /> : <Cpu className="h-4 w-4" />}
                {miner.name}
              </CardTitle>
              <Badge variant={getStatusColor(miner.hashrate, miner.shares_accepted)}>
                {getStatusColor(miner.hashrate, miner.shares_accepted) === 'success' ? 'Mining' : 
                 getStatusColor(miner.hashrate, miner.shares_accepted) === 'warning' ? 'Starting' : 'Offline'}
              </Badge>
            </CardHeader>
            <CardContent className="space-y-3">
              <div className="grid gap-2">
                <div>
                  <p className="text-xs text-muted-foreground">Hashrate</p>
                  <p className="font-mono text-lg font-bold">{formatHashrate(miner.hashrate)}</p>
                </div>
                <div>
                  <p className="text-xs text-muted-foreground">Shares</p>
                  <p className="font-mono text-lg flex items-center gap-2">
                    <span className="text-green-600">✅ {miner.shares_accepted}</span>
                    <span className="text-red-600">❌ {miner.shares_rejected}</span>
                  </p>
                </div>
                <div>
                  <p className="text-xs text-muted-foreground">Uptime</p>
                  <p className="font-mono text-sm">{formatUptime(miner.uptime_start)}</p>
                </div>
                <div>
                  <p className="text-xs text-muted-foreground">Pool</p>
                  <p className="font-mono text-xs truncate">{miner.pool}</p>
                </div>
              </div>
              <div className="pt-2 border-t">
                <p className="text-xs text-muted-foreground">Wallet</p>
                <p className="font-mono text-xs truncate" title={miner.wallet}>
                  {miner.wallet.slice(0, 12)}...{miner.wallet.slice(-8)}
                </p>
              </div>
              {miner.last_block && (
                <div className="pt-2 border-t bg-green-50 dark:bg-green-900/20 rounded p-2">
                  <p className="text-xs text-green-700 dark:text-green-400 flex items-center gap-1">
                    <CheckCircle className="h-3 w-3" /> Last Block: {new Date(miner.last_block).toLocaleTimeString()}
                  </p>
                </div>
              )}
            </CardContent>
          </Card>
        ))}
      </div>

      {/* Thought Process / Monitoring Logic */}
      <div className="grid gap-6 lg:grid-cols-2">
        <Card>
          <CardHeader>
            <CardTitle className="flex items-center gap-2 text-lg">
              <Brain className="h-5 w-5" />
              Monitor Thought Process
            </CardTitle>
          </CardHeader>
          <CardContent>
            <div className="space-y-3 font-mono text-sm">
              <div className="p-3 bg-muted/50 rounded">
                <p className="text-muted-foreground">🔍 Scanning miner logs via journalctl...</p>
                <p className="text-primary">→ Following: rvn-miner, gpu-miner, cpuminer-ltc, cpuminer-doge</p>
              </div>
              <div className="p-3 bg-muted/50 rounded">
                <p className="text-muted-foreground">⛏️ Parsing hashrate patterns...</p>
                <p className="text-primary">→ Regex: /(\\d+\\.?\\d*)\\s*(MH\\/s|GH\\/s|KH\\/s)/i</p>
              </div>
              <div className="p-3 bg-muted/50 rounded">
                <p className="text-muted-foreground">📊 Tracking share submissions...</p>
                <p className="text-primary">→ Keywords: 'Accepted', 'Rejected', 'Share'</p>
              </div>
              <div className="p-3 bg-muted/50 rounded">
                <p className="text-muted-foreground">🎯 Detecting block finds...</p>
                <p className="text-primary">→ Patterns: 'Block found', 'New block.*height', 'Block \\d+.*accepted'</p>
              </div>
              <div className="p-3 bg-green-50 dark:bg-green-900/20 rounded border border-green-200 dark:border-green-800">
                <p className="text-muted-foreground">🔔 Notification triggers...</p>
                <p className="text-green-700 dark:text-green-400">→ On block found: Send webhook (Discord/Telegram/ntfy)</p>
                <p className="text-green-700 dark:text-green-400">→ Include: wallet address, pool, timestamp, currency</p>
              </div>
              <div className="p-3 bg-blue-50 dark:bg-blue-900/20 rounded border border-blue-200 dark:border-blue-800">
                <p className="text-muted-foreground">🎮 Steam game detection...</p>
                <p className="text-blue-700 dark:text-blue-400">→ Checking nvidia-smi for VRAM &gt; 500MB</p>
                <p className="text-blue-700 dark:text-blue-400">→ Auto-stop miners on game launch, restart on exit</p>
              </div>
            </div>
          </CardContent>
        </Card>

        {/* Live Log Output */}
        <Card>
          <CardHeader>
            <CardTitle className="flex items-center gap-2 text-lg">
              <Terminal className="h-5 w-5" />
              Live Output Log
            </CardTitle>
          </CardHeader>
          <CardContent>
            <div className="max-h-96 overflow-y-auto font-mono text-xs space-y-1">
              {loading ? (
                <div className="flex items-center justify-center py-8">
                  <Loader2 className="h-6 w-6 animate-spin text-primary" />
                  <span className="ml-2 text-muted">Loading logs...</span>
                </div>
              ) : logs.length === 0 ? (
                <div className="text-center py-8 text-muted-foreground">
                  No logs available yet. Mining monitor may not be sending to API.
                </div>
              ) : (
                logs.slice(0, 50).map((log, index) => (
                  <div
                    key={index}
                    onClick={() => setSelectedLog(log)}
                    className={cn(
                      'p-2 rounded cursor-pointer transition-colors hover:bg-accent border-l-2',
                      selectedLog === log ? 'bg-accent border-primary' : 'border-transparent'
                    )}
                  >
                    <div className="flex items-center gap-2 text-muted-foreground">
                      <span className="text-xs">{new Date(log.timestamp).toLocaleTimeString()}</span>
                      <Badge variant="outline" className="text-xs px-1 py-0">{log.source}</Badge>
                    </div>
                    {log.parsed && (
                      <div className="mt-1 ml-6 space-y-1 text-green-700 dark:text-green-400">
                        <div>Type: {log.parsed.type}</div>
                        <div>Miners: {Object.keys(log.parsed.miners).join(', ')}</div>
                        {Object.entries(log.parsed.miners).map(([k, m]) => (
                          <div key={k} className="ml-2">
                            {m.name}: {m.hashrate} | ✅{m.shares_accepted} ❌{m.shares_rejected}
                          </div>
                        ))}
                      </div>
                    )}
                    {!log.parsed && (
                      <div className="mt-1 ml-6 text-xs text-muted-foreground truncate">
                        {log.content.slice(0, 200)}
                      </div>
                    )}
                  </div>
                ))
              )}
            </div>
          </CardContent>
        </Card>
      </div>

      {/* Selected Log Detail */}
      {selectedLog && (
        <Card>
          <CardHeader className="flex flex-row items-center justify-between">
            <CardTitle className="flex items-center gap-2">
              <Terminal className="h-5 w-5" />
              Log Detail
            </CardTitle>
            <button onClick={() => setSelectedLog(null)} className="text-sm text-muted-foreground hover:text-foreground">
              Close
            </button>
          </CardHeader>
          <CardContent>
            <pre className="font-mono text-xs bg-muted p-4 rounded overflow-auto max-h-96">
              {JSON.stringify(selectedLog.parsed || selectedLog.content, null, 2)}
            </pre>
          </CardContent>
        </Card>
      )}

      {/* Configuration */}
      <Card>
        <CardHeader>
          <CardTitle className="flex items-center gap-2">
            <Wallet className="h-5 w-5" />
            Miner Configuration
          </CardTitle>
        </CardHeader>
        <CardContent>
          <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-4 text-sm">
            <div className="p-3 bg-muted/50 rounded">
              <p className="font-medium">GPU Miner - SRBMiner (BTC payout)</p>
              <p className="text-muted-foreground">Pool: autolykos.auto.nicehash.com:9200</p>
              <p className="font-mono text-xs">Wallet: 33oBrFCtn7SvqULsERymwtwmM8mXSrgcd9.rig1</p>
              <p className="text-muted-foreground">Algorithm: autolykos2 | GPU: RTX 3050 Laptop</p>
            </div>
            <div className="p-3 bg-muted/50 rounded">
              <p className="font-medium">BTC CPU Solo Miner</p>
              <p className="text-muted-foreground">Pool: solo.ckpool.org:3333 (SOLO)</p>
              <p className="font-mono text-xs">Wallet: 33oBrFCtn7SvqULsERymwtwmM8mXSrgcd9</p>
              <p className="text-muted-foreground">Algorithm: sha256d | Threads: 2</p>
            </div>
            <div className="p-3 bg-muted/50 rounded">
              <p className="font-medium">LTC CPU Miner</p>
              <p className="text-muted-foreground">Pool: ltc.viabci.io:3333 (PPLNS)</p>
              <p className="font-mono text-xs">Wallet: MQ3qudKtDzSmwg7tHUV7JZTXizLYBtzffj.rig1</p>
              <p className="text-muted-foreground">Algorithm: scrypt | Threads: 4</p>
            </div>
            <div className="p-3 bg-muted/50 rounded">
              <p className="font-medium">DOGE CPU Miner</p>
              <p className="text-muted-foreground">Pool: scrypt.mine.zpool.ca:3433</p>
              <p className="font-mono text-xs">Wallet: Dai6AHB6D4M152PWjnHNFF8v.rig1</p>
              <p className="text-muted-foreground">Algorithm: scrypt | Threads: 6</p>
            </div>
          </div>
        </CardContent>
      </Card>
    </div>
  );
}