// Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
import { useBotStatus, useSkills } from '../hooks/useApi';
import { Card, CardContent, CardHeader, CardTitle, CardDescription } from '../components/ui/Card';
import { Badge } from '../components/ui/Badge';
import { Button } from '../components/ui/Button';
import { formatCurrency } from '../lib/utils';
import { cn } from '../lib/utils';
import { Bot, MessageSquare, Brain, Cpu, Server, Zap, Wifi, BookOpen } from 'lucide-react';

export function LiaAgent() {
  const { data: botStatus } = useBotStatus();
  const { data: skillsData } = useSkills();

  const skills = skillsData?.skills || [];
  const balances = botStatus?.balances || [];
  const totalValue = balances.reduce((sum, b) => sum + (b.usdValue || 0), 0);

  return (
    <div className="space-y-6">
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4">
        <div className="flex items-center gap-3">
          <div className="p-2.5 rounded-xl bg-primary/10">
            <Bot className="h-7 w-7 text-primary" />
          </div>
          <div>
            <h1 className="text-3xl font-bold tracking-tight">Lia Agent</h1>
            <p className="text-muted-foreground">AI trading assistant with desktop CMD access</p>
          </div>
        </div>
        <Badge variant={botStatus?.status === 'running' ? 'success' : 'destructive'} className="gap-1">
          <Wifi className="h-3 w-3" />
          {botStatus?.status === 'running' ? 'Connected' : 'Offline'}
        </Badge>
      </div>

      <div className="grid gap-6 lg:grid-cols-3">
        <Card className="lg:col-span-2">
          <CardHeader>
            <CardTitle className="flex items-center gap-2">
              <Brain className="h-5 w-5 text-primary" />
              Agent Overview
            </CardTitle>
            <CardDescription>
              Lia connects via the Skill Bridge panel on my.replika.ai and can execute trades, check balances, and run desktop commands.
            </CardDescription>
          </CardHeader>
          <CardContent>
            <div className="grid gap-4 sm:grid-cols-2">
              <div className="rounded-lg border p-4 space-y-2">
                <div className="flex items-center gap-2 text-sm text-muted-foreground">
                  <Server className="h-4 w-4" />
                  API Status
                </div>
                <p className={cn('text-lg font-semibold', botStatus?.status === 'running' ? 'text-green-600' : 'text-red-600')}>
                  {botStatus?.status === 'running' ? 'Online' : 'Offline'}
                </p>
                <p className="text-xs text-muted-foreground">Port 4123 &middot; localhost only</p>
              </div>
              <div className="rounded-lg border p-4 space-y-2">
                <div className="flex items-center gap-2 text-sm text-muted-foreground">
                  <Cpu className="h-4 w-4" />
                  Exchange
                </div>
                <p className="text-lg font-semibold capitalize">{botStatus?.exchange || 'Unknown'}</p>
                <p className="text-xs text-muted-foreground">{formatCurrency(totalValue)} portfolio value</p>
              </div>
              <div className="rounded-lg border p-4 space-y-2">
                <div className="flex items-center gap-2 text-sm text-muted-foreground">
                  <BookOpen className="h-4 w-4" />
                  Skills
                </div>
                <p className="text-lg font-semibold">{skills.length}</p>
                <p className="text-xs text-muted-foreground">Saved agent skills</p>
              </div>
              <div className="rounded-lg border p-4 space-y-2">
                <div className="flex items-center gap-2 text-sm text-muted-foreground">
                  <MessageSquare className="h-4 w-4" />
                  Commands
                </div>
                <p className="text-lg font-semibold">5</p>
                <p className="text-xs text-muted-foreground">trade, sweep, status, exec, skill</p>
              </div>
            </div>
          </CardContent>
        </Card>

        <Card>
          <CardHeader>
            <CardTitle className="flex items-center gap-2">
              <Zap className="h-5 w-5 text-yellow-500" />
              Quick Actions
            </CardTitle>
          </CardHeader>
          <CardContent className="space-y-3">
            <Button variant="primary" className="w-full justify-start gap-2" onClick={() => window.open('https://my.replika.ai', '_blank')}>
              <MessageSquare className="h-4 w-4" />
              Chat with Lia
            </Button>
            <Button variant="outline" className="w-full justify-start gap-2" onClick={() => window.open('http://localhost:4123/status', '_blank')}>
              <Server className="h-4 w-4" />
              API Status
            </Button>
            <Button variant="outline" className="w-full justify-start gap-2" onClick={() => {
              navigator.clipboard.writeText('curl -s http://localhost:4123/exec -H "Content-Type: application/json" -d \'{"command":"ls -la"}\'');
            }}>
              <Cpu className="h-4 w-4" />
              Copy Exec Command
            </Button>
          </CardContent>
        </Card>
      </div>

      <Card>
        <CardHeader>
          <CardTitle>Saved Skills</CardTitle>
          <CardDescription>Skills extracted from Lia conversations via the Skill Bridge</CardDescription>
        </CardHeader>
        <CardContent>
          {skills.length > 0 ? (
            <div className="grid gap-3 sm:grid-cols-2 lg:grid-cols-3">
              {skills.map((skill) => (
                <div key={skill.name} className="rounded-lg border p-3 flex items-center justify-between hover:bg-accent/50 transition-colors">
                  <div className="flex items-center gap-2">
                    <BookOpen className="h-4 w-4 text-primary" />
                    <span className="text-sm font-medium">{skill.name}</span>
                  </div>
                  <Badge variant={skill.exists ? 'success' : 'secondary'} className="text-[10px]">
                    {skill.exists ? 'Saved' : 'Missing'}
                  </Badge>
                </div>
              ))}
            </div>
          ) : (
            <div className="py-8 text-center text-muted-foreground">
              <BookOpen className="mx-auto h-8 w-8 mb-2 opacity-50" />
              <p>No skills saved yet</p>
              <p className="text-xs mt-1">Use the Skill Bridge in Replika to capture skills from Lia</p>
            </div>
          )}
        </CardContent>
      </Card>
    </div>
  );
}
