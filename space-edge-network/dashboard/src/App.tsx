// Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
import { BrowserRouter, Routes, Route } from 'react-router-dom';
import { QueryClient, QueryClientProvider } from '@tanstack/react-query';
import { Layout } from './components/layout/Layout';
import { SatelliteGridPage } from './pages/SatelliteGrid';
import { MiningPage } from './pages/Mining';
import { SecurityPage } from './pages/Security';
import { EdgePage } from './pages/Edge';
import { CerebellumPage } from './pages/Cerebellum';
import { PatrolsPage } from './pages/Patrols';
import { QuantumLoopPage } from './pages/QuantumLoop';
import { DragoonRuntimePage } from './pages/DragoonRuntime';

const queryClient = new QueryClient({
  defaultOptions: {
    queries: {
      retry: 1,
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
            <Route index element={<SatelliteGridPage />} />
            <Route path="mining" element={<MiningPage />} />
            <Route path="security" element={<SecurityPage />} />
            <Route path="edge" element={<EdgePage />} />
            <Route path="cerebellum" element={<CerebellumPage />} />
            <Route path="patrols" element={<PatrolsPage />} />
            <Route path="quantum-loop" element={<QuantumLoopPage />} />
            <Route path="dragoon" element={<DragoonRuntimePage />} />
          </Route>
        </Routes>
      </BrowserRouter>
    </QueryClientProvider>
  );
}

export default App;
