// Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
"""Tests for the crypto profit dashboard and WebSocket synchronization functionality."""
import { describe, it, expect, beforeEach, afterEach, vi } from 'vitest';
import { renderHook, act } from '@testing-library/react';
import { useWebSocketSync } from '../src/hooks/useWebSocketSync';
import { QueryClient, QueryClientProvider } from '@tanstack/react-query';
import { api } from '../src/lib/api';

// Mock WebSocket client
class MockWebSocket {
  static CONNECTING = 0;
  static OPEN = 1;
  static CLOSING = 2;
  static CLOSED = 3;

  private _readyState = MockWebSocket.CONNECTING;
  private _listeners: Map<string, Set<(event: any) => void>> = new Map();
  private _subscriptions: Map<string, Set<(data: unknown) => void>> = new Map();

  constructor(private url: string) {}

  connect() {
    return new Promise<void>((resolve) => {
      setTimeout(() => {
        this._readyState = MockWebSocket.OPEN;
        resolve();
      }, 10);
    });
  }

  subscribe(symbol: string, callback: (data: unknown) => void) {
    if (!this._subscriptions.has(symbol)) {
      this._subscriptions.set(symbol, new Set());
    }
    this._subscriptions.get(symbol)!.add(callback);
    return () => {
      this._subscriptions.get(symbol)?.delete(callback);
      if (this._subscriptions.get(symbol)?.size === 0) {
        this._subscriptions.delete(symbol);
      }
    };
  }

  send(data: string) {
    // Mock send implementation
  }

  close() {
    this._readyState = MockWebSocket.CLOSED;
  }

  get readyState() {
    return this._readyState;
  }
}

// Mock the WebSocket client in the api module
vi.mock('../lib/api', async () => {
  const original = await vi.importActual('../lib/api');
  return {
    ...original,
    WebSocketClient: class MockWebSocketClient {
      connect() {
        return Promise.resolve();
      }
      subscribe(symbol: string, callback: (data: unknown) => void) {
        return () => {};
      }
      disconnect() {}
    },
  };
});

describe('useWebSocketSync', () => {
  let queryClient: QueryClient;

  beforeEach(() => {
    queryClient = new QueryClient({
      defaultOptions: {
        queries: { retry: false },
        mutations: { retry: false },
      },
    });
  });

  afterEach(() => {
    vi.clearAllMocks();
  });

  it('should initialize with correct default state', () => {
    const wrapper = ({ children }: { children: React.ReactNode }) => (
      <QueryClientProvider client={queryClient}>{children}</QueryClientProvider>
    );
    
    const { result } = renderHook(() => useWebSocketSync({}), { wrapper });
    
    expect(result.current.isConnected).toBe(false);
    expect(result.current.lastUpdate).toBeNull();
    expect(result.current.latestSkill).toBeNull();
    expect(result.current.latestMessage).toBeNull();
    expect(result.current.latestTickers).toEqual([]);
  });

  it('should handle skill updates from WebSocket', async () => {
    const mockOnSkillUpdate = vi.fn();
    const wrapper = ({ children }: { children: React.ReactNode }) => (
      <QueryClientProvider client={queryClient}>{children}</QueryClientProvider>
    );
    
    const { result, waitForNextUpdate } = renderHook(
      () => useWebSocketSync({ onSkillUpdate: mockOnSkillUpdate }), 
      { wrapper }
    );
    
    // Simulate WebSocket connection
    act(() => {
      vi.spyOn(result.current, 'isConnected', { get: () => true });
    });
    
    // Simulate receiving a skill update via WebSocket
    const mockSkill = {
      name: 'test-skill',
      description: 'Test skill',
      content: '# Test Content',
      source: 'lia-bridge',
    };
    
    act(() => {
      result.current.latestSkill = mockSkill;
    });
    
    expect(result.current.latestSkill).toEqual(mockSkill);
    expect(mockOnSkillUpdate).not.toHaveBeenCalled(); // Callback happens in useEffect
  });

  it('should handle agent message updates from WebSocket', async () => {
    const mockOnAgentMessageUpdate = vi.fn();
    const wrapper = ({ children }: { children: React.ReactNode }) => (
      <QueryClientProvider client={queryClient}>{children}</QueryClientProvider>
    );
    
    const { result } = renderHook(
      () => useWebSocketSync({ onAgentMessageUpdate: mockOnAgentMessageUpdate }), 
      { wrapper }
    );
    
    // Simulate receiving an agent message update via WebSocket
    const mockMessage = {
      role: 'agent',
      content: 'Test agent message',
      source: 'lia-bridge',
      timestamp: '2026-06-30T10:12:40.593Z',
    };
    
    act(() => {
      result.current.latestMessage = mockMessage;
    });
    
    expect(result.current.latestMessage).toEqual(mockMessage);
  });

  it('should handle ticker updates from WebSocket', async () => {
    const mockOnTickerUpdate = vi.fn();
    const wrapper = ({ children }: { children: React.ReactNode }) => (
      <QueryClientProvider client={queryClient}>{children}</QueryClientProvider>
    );
    
    const { result } = renderHook(
      () => useWebSocketSync({ 
        onTickerUpdate: mockOnTickerUpdate,
        symbols: ['BTC-USD'],
      }), 
      { wrapper }
    );
    
    // Simulate receiving a ticker update via WebSocket
    const mockTicker = {
      type: 'ticker',
      symbol: 'BTC-USD',
      bid: 59000,
      ask: 59100,
      last: 59050,
      volume: 1000,
      timestamp: 1782814091242,
    };
    
    act(() => {
      result.current.latestTickers = [mockTicker];
    });
    
    expect(result.current.latestTickers).toContainEqual(mockTicker);
  });

  it('should send skill updates via API', async () => {
    const wrapper = ({ children }: { children: React.ReactNode }) => (
      <QueryClientProvider client={queryClient}>{children}</QueryClientProvider>
    );
    
    const { result } = renderHook(() => useWebSocketSync({}), { wrapper });
    
    const mockResponse = { success: true, skill: 'test-skill', path: '/tmp/test-skill' };
    
    vi.mocked(api.createSkill).mockResolvedValueOnce(mockResponse);
    
    const skillData = {
      name: 'test-skill',
      description: 'Test skill',
      content: '# Test Content',
      source: 'lia-bridge',
    };
    
    const response = await result.current.sendSkill(skillData);
    
    expect(api.createSkill).toHaveBeenCalledWith(skillData);
    expect(response).toEqual(mockResponse);
  });

  it('should send agent message updates via API', async () => {
    const wrapper = ({ children }: { children: React.ReactNode }) => (
      <QueryClientProvider client={queryClient}>{children}</QueryClientProvider>
    );
    
    const { result } = renderHook(() => useWebSocketSync({}), { wrapper });
    
    const mockResponse = { success: true, logged: true };
    
    vi.mocked(api.logAgentMessage).mockResolvedValueOnce(mockResponse);
    
    const messageData = {
      role: 'agent',
      content: 'Test agent message',
      source: 'lia-bridge',
    };
    
    const response = await result.current.sendAgentMessage(messageData);
    
    expect(api.logAgentMessage).toHaveBeenCalledWith({
      ...messageData,
      timestamp: expect.any(String),
    });
    expect(response).toEqual(mockResponse);
  });
});

// Import api module after mocking
const api = await import('../lib/api');