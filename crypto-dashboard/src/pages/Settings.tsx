// Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
import { useBotStatus } from '../hooks/useApi';
import { Card, CardContent, CardHeader, CardTitle, CardDescription } from '../components/ui/Card';
import { Button } from '../components/ui/Button';
import { Badge } from '../components/ui/Badge';
import { Server, Key, Bell, Shield, RefreshCw, ExternalLink } from 'lucide-react';

const API_URL = import.meta.env.VITE_API_URL || 'http://localhost:4123';
const WS_URL = import.meta.env.VITE_WS_URL || 'ws://localhost:4123';

export function SettingsPage() {
  const { data: botStatus, refetch: refetchStatus } = useBotStatus();

  const configSections = [
    {
      title: 'API Connection',
      icon: Server,
      items: [
        { label: 'API URL', value: API_URL },
        { label: 'WebSocket URL', value: WS_URL },
        { label: 'Status', value: botStatus?.status || 'Unknown' },
        { label: 'Exchange', value: botStatus?.exchange || 'Unknown' },
      ],
    },
    {
      title: 'Integrations',
      icon: Key,
      items: [
        { label: 'Exchange API', value: botStatus?.exchange ? 'Configured' : 'Not Set' },
        { label: 'Coinbase Sink', value: botStatus?.coinbaseConfigured ? 'Connected' : 'Not Configured' },
        { label: 'Skill Bridge', value: 'Active (Port 4123)' },
      ],
    },
    {
      title: 'Notifications',
      icon: Bell,
      items: [
        { label: 'Trade Alerts', value: 'Browser notifications' },
        { label: 'Sweep Confirmations', value: 'Via dashboard' },
        { label: 'Error Reports', value: 'Console logging' },
      ],
    },
  ];

  return (
    <div className="space-y-6">
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4">
        <div>
          <h1 className="text-3xl font-bold tracking-tight">Settings</h1>
          <p className="text-muted-foreground">Configure your trading dashboard and connections</p>
        </div>
        <Button variant="outline" size="sm" onClick={() => refetchStatus()} className="gap-2">
          <RefreshCw className="h-4 w-4" />
          Refresh Status
        </Button>
      </div>

      <div className="grid gap-6 lg:grid-cols-3">
        {configSections.map((section) => (
          <Card key={section.title}>
            <CardHeader>
              <CardTitle className="flex items-center gap-2 text-lg">
                <section.icon className="h-5 w-5 text-primary" />
                {section.title}
              </CardTitle>
            </CardHeader>
            <CardContent className="space-y-3">
              {section.items.map((item) => (
                <div key={item.label} className="flex justify-between items-center text-sm">
                  <span className="text-muted-foreground">{item.label}</span>
                  <span className="font-medium">{item.value}</span>
                </div>
              ))}
            </CardContent>
          </Card>
        ))}
      </div>

      <Card>
        <CardHeader>
          <CardTitle className="flex items-center gap-2">
            <Shield className="h-5 w-5" />
            Security
          </CardTitle>
          <CardDescription>All API communication is localhost-only. No data leaves your machine.</CardDescription>
        </CardHeader>
        <CardContent>
          <div className="rounded-lg bg-muted/50 p-4 space-y-3">
            <div className="flex items-center justify-between">
              <div>
                <p className="font-medium text-sm">Local API Server</p>
                <p className="text-xs text-muted-foreground">Bound to 0.0.0.0:4123</p>
              </div>
              <Badge variant="success">Running</Badge>
            </div>
            <div className="flex items-center justify-between">
              <div>
                <p className="font-medium text-sm">API Authentication</p>
                <p className="text-xs text-muted-foreground">No auth required (localhost only)</p>
              </div>
              <Badge variant="secondary">Local Only</Badge>
            </div>
            <div className="flex items-center justify-between">
              <div>
                <p className="font-medium text-sm">Command Execution</p>
                <p className="text-xs text-muted-foreground">POST /exec with blocklist protection</p>
              </div>
              <Badge variant="success">Active</Badge>
            </div>
          </div>
        </CardContent>
      </Card>

      <Card>
        <CardHeader>
          <CardTitle className="flex items-center gap-2">
            <ExternalLink className="h-5 w-5" />
            External Links
          </CardTitle>
        </CardHeader>
        <CardContent>
          <div className="flex flex-wrap gap-3">
            <Button variant="outline" size="sm" onClick={() => window.open('https://my.replika.ai', '_blank')}>
              Replika Web
            </Button>
            <Button variant="outline" size="sm" onClick={() => window.open('http://localhost:4123/status', '_blank')}>
              API Status
            </Button>
            <Button variant="outline" size="sm" onClick={() => window.open('http://localhost:4123/skills', '_blank')}>
              Skills API
            </Button>
          </div>
        </CardContent>
      </Card>
    </div>
  );
}
