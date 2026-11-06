// Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
import { NavLink } from 'react-router-dom';
import { X, LayoutDashboard, TrendingUp, Coins, Bot, Settings, Shield, BarChart3 } from 'lucide-react';
import { cn } from '../../lib/utils';

const navigation = [
  { name: 'Dashboard', href: '/', icon: LayoutDashboard },
  { name: 'Trading', href: '/trading', icon: TrendingUp },
  { name: 'BURN Token', href: '/burn', icon: Coins },
  { name: 'Lia Agent', href: '/lia', icon: Bot },
  { name: 'Analytics', href: '/analytics', icon: BarChart3 },
  { name: 'Settings', href: '/settings', icon: Settings },
];

export function Sidebar() {

  return (
    <aside
      className={cn(
        'fixed left-0 top-0 z-40 h-screen w-64 transform bg-card border-r border-border transition-transform duration-300 ease-in-out lg:translate-x-0',
        'translate-x-0'
      )}
      aria-label="Main navigation"
    >
      <div className="flex h-full flex-col">
        <div className="flex h-16 items-center justify-between px-4 border-b border-border">
          <NavLink to="/" className="flex items-center gap-2 font-bold text-xl text-foreground">
            <Shield className="h-6 w-6 text-primary" />
            <span>CryptoDash</span>
          </NavLink>
          <button
            className="lg:hidden p-1 rounded hover:bg-accent"
            aria-label="Close sidebar"
          >
            <X className="h-5 w-5" />
          </button>
        </div>

        <nav className="flex-1 space-y-1 p-4" aria-label="Main navigation">
          {navigation.map((item) => (
            <NavLink
              key={item.name}
              to={item.href}
              className={({ isActive }) =>
                cn(
                  'flex items-center gap-3 rounded-lg px-3 py-2.5 text-sm font-medium transition-colors',
                  isActive
                    ? 'bg-primary text-primary-foreground shadow-sm'
                    : 'text-muted-foreground hover:bg-accent hover:text-accent hover:text-accent-foreground'
                )
              }
            >
              <item.icon className="h-5 w-5 shrink-0" aria-hidden="true" />
              {item.name}
            </NavLink>
          ))}
        </nav>

        <div className="border-t border-border p-4">
          <div className="rounded-lg bg-muted/50 p-3">
            <p className="text-xs font-medium text-muted-foreground uppercase tracking-wider mb-2">
              Quick Stats
            </p>
            <div className="grid grid-cols-2 gap-2 text-xs">
              <div>
                <p className="text-muted-foreground">Status</p>
                <p className="font-medium text-green-600 dark:text-green-400">Running</p>
              </div>
              <div>
                <p className="text-muted-foreground">Pairs</p>
                <p className="font-medium">3 Active</p>
              </div>
            </div>
          </div>
        </div>
      </div>
    </aside>
  );
}