// Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
import { BrowserRouter, Routes, Route } from 'react-router-dom';
import { QueryClient, QueryClientProvider } from '@tanstack/react-query';
import { Layout } from './components/layout/Layout';
import { Dashboard } from './pages/Dashboard';
import { TradingDashboard } from './pages/TradingDashboard';
import { BurnTokenDashboard } from './pages/BurnTokenDashboard';
import { LiaAgent } from './pages/LiaAgent';
import { Analytics } from './pages/Analytics';
import { SettingsPage } from './pages/Settings';
import { SatelliteGridPage } from './pages/SatelliteGrid';

const queryClient = new QueryClient({
  defaultOptions: {
    queries: {
      retry: 2,
      staleTime: 5000,
      refetchOnWindowFocus: false,
    },
  },
});

function App() {
  return (
    <QueryClientProvider client={queryClient}>
      <BrowserRouter>
        <Routes>
          <Route element={<Layout />}>
            <Route index element={<Dashboard />} />
            <Route path="trading" element={<TradingDashboard />} />
            <Route path="burn" element={<BurnTokenDashboard />} />
            <Route path="lia" element={<LiaAgent />} />
            <Route path="analytics" element={<Analytics />} />
            <Route path="settings" element={<SettingsPage />} />
            <Route path="satellite-grid" element={<SatelliteGridPage />} />
          </Route>
        </Routes>
      </BrowserRouter>
    </QueryClientProvider>
  );
}

export default App;
