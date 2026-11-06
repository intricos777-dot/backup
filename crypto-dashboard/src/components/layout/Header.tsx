// Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
import { useState } from 'react';
import { Moon, Sun, Bell, Search, Menu, LogOut, User, Settings, Wifi, AlertCircle, CheckCircle } from 'lucide-react';
import { Button } from '../ui/Button';
import { cn } from '../../lib/utils';
import { useBotStatus } from '../../hooks/useApi';

interface HeaderProps {
  onMenuClick: () => void;
}

export function Header({ onMenuClick }: HeaderProps) {
  const [darkMode, setDarkMode] = useState(false);
  const [notificationsOpen, setNotificationsOpen] = useState(false);
  const [userMenuOpen, setUserMenuOpen] = useState(false);
  const { data: botStatus } = useBotStatus();

  const connectionStatus = botStatus?.status === 'running' ? 'connected' : 'disconnected';

  return (
    <header
      className={cn(
        'sticky top-0 z-30 h-16 bg-background/95 backdrop-blur supports-[backdrop-filter]:bg-background/60 border-b border-border',
        'lg:pl-64'
      )}
    >
      <div className="flex h-full items-center justify-between px-4 gap-4">
        <div className="flex items-center gap-4">
          <Button variant="ghost" size="icon" onClick={onMenuClick} className="lg:hidden" aria-label="Open menu">
            <Menu className="h-5 w-5" />
          </Button>
          
          <div className="relative hidden sm:block">
            <Search className="absolute left-3 top-1/2 h-4 w-4 -translate-y-1/2 text-muted-foreground" />
            <input
              type="search"
              placeholder="Search commands, pairs..."
              className="h-9 w-64 rounded-md border border-input bg-background pl-10 pr-4 text-sm focus:outline-none focus:ring-2 focus:ring-ring"
              aria-label="Search"
            />
          </div>
        </div>

        <div className="flex items-center gap-2">
          <div className="hidden sm:flex items-center gap-1.5 px-2.5 py-1 rounded-full bg-muted">
            {connectionStatus === 'connected' ? (
              <>
                <CheckCircle className="h-3 w-3 text-green-500" />
                <span className="text-xs font-medium text-green-600 dark:text-green-400">Live</span>
              </>
            ) : (
              <>
                <AlertCircle className="h-3 w-3 text-red-500" />
                <span className="text-xs font-medium text-red-600 dark:text-red-400">Offline</span>
              </>
            )}
          </div>

          <Button variant="ghost" size="icon" onClick={() => setDarkMode(!darkMode)} aria-label="Toggle dark mode">
            {darkMode ? <Sun className="h-5 w-5" /> : <Moon className="h-5 w-5" />}
          </Button>

          <Button variant="ghost" size="icon" onClick={() => setNotificationsOpen(!notificationsOpen)} aria-label="Notifications">
            <Bell className="h-5 w-5" />
            <span className="absolute -top-1 -right-1 h-4 w-4 rounded-full bg-red-500 text-[10px] font-medium text-white flex items-center justify-center">
              3
            </span>
          </Button>

          <div className="relative">
            <Button variant="ghost" size="icon" onClick={() => setUserMenuOpen(!userMenuOpen)} aria-label="User menu" className="gap-2">
              <div className="h-8 w-8 rounded-full bg-primary/20 flex items-center justify-center">
                <User className="h-4 w-4 text-primary" />
              </div>
              <span className="hidden sm:block text-sm font-medium">Demo User</span>
            </Button>
            
            {userMenuOpen && (
              <>
                <div className="fixed inset-0 z-40" onClick={() => setUserMenuOpen(false)} />
                <div className="absolute right-0 mt-2 w-56 rounded-md border bg-card py-1 shadow-lg z-50">
                  <div className="px-4 py-2 border-b border-border">
                    <p className="text-sm font-medium">Demo User</p>
                    <p className="text-xs text-muted-foreground">pro@cryptodash.io</p>
                  </div>
                  <button className="flex w-full items-center gap-2 px-4 py-2 text-sm hover:bg-accent" onClick={() => setUserMenuOpen(false)}>
                    <User className="h-4 w-4" />
                    Profile
                  </button>
                  <button className="flex w-full items-center gap-2 px-4 py-2 text-sm hover:bg-accent" onClick={() => setUserMenuOpen(false)}>
                    <Settings className="h-4 w-4" />
                    Settings
                  </button>
                  <button className="flex w-full items-center gap-2 px-4 py-2 text-sm hover:bg-accent" onClick={() => setUserMenuOpen(false)}>
                    <Wifi className="h-4 w-4" />
                    API Keys
                  </button>
                  <hr className="my-1 border-border" />
                  <button className="flex w-full items-center gap-2 px-4 py-2 text-sm text-destructive hover:bg-accent" onClick={() => setUserMenuOpen(false)}>
                    <LogOut className="h-4 w-4" />
                    Sign out
                  </button>
                </div>
              </>
            )}
          </div>
        </div>
      </div>
    </header>
  );
}