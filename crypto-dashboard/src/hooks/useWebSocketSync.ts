// Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
import { useState, useEffect, useCallback } from 'react';
import { api, WebSocketClient, WebSocketMessage } from '../lib/api';

export interface SkillSyncMessage {
  type: 'skill';
  skill: {
    name: string;
    description: string;
    content: string;
    source: string;
  };
}

export interface AgentMessageSync {
  type: 'agent-message';
  message: {
    role: string;
    content: string;
    source: string;
    timestamp: string;
  };
}

export interface TickerSync {
  type: 'ticker';
  symbol: string;
  bid: number;
  ask: number;
  last: number;
  volume: number;
  timestamp: number;
}

export type SyncMessage = SkillSyncMessage | AgentMessageSync | TickerSync;

interface UseWebSocketSyncOptions {
  onSkillUpdate?: (skill: SkillSyncMessage['skill']) => void;
  onAgentMessageUpdate?: (message: AgentMessageSync['message']) => void;
  onTickerUpdate?: (ticker: TickerSync) => void;
  symbols?: string[];
}

export function useWebSocketSync({
  onSkillUpdate,
  onAgentMessageUpdate,
  onTickerUpdate,
  symbols = ['BTC-USD', 'ETH-USD'],
}: UseWebSocketSyncOptions) {
  const [wsClient] = useState(() => new WebSocketClient());
  const [isConnected, setIsConnected] = useState(false);
  const [lastUpdate, setLastUpdate] = useState<Date | null>(null);
  const [latestSkill, setLatestSkill] = useState<SkillSyncMessage['skill'] | null>(null);
  const [latestMessage, setLatestMessage] = useState<AgentMessageSync['message'] | null>(null);
  const [latestTickers, setLatestTickers] = useState<TickerSync[]>([]);

  // Subscribe to symbols when connected
  useEffect(() => {
    if (isConnected) {
      symbols.forEach((symbol) => {
        wsClient.subscribe(symbol, (data) => {
          const message = data as WebSocketMessage;
          if (message.type === 'ticker') {
            setLatestTickers(prev => [message, ...prev].slice(0, 10));
            onTickerUpdate?.(message);
            setLastUpdate(new Date());
          }
        });
      });
      
      // Subscribe to skills and agent messages
      wsClient.subscribe('skills', (data) => {
        const message = data as WebSocketMessage;
        if (message.type === 'skill' && message.data) {
          setLatestSkill(message.data);
          onSkillUpdate?.(message.data);
          setLastUpdate(new Date());
        }
      });
      
      wsClient.subscribe('agent-messages', (data) => {
        const message = data as WebSocketMessage;
        if (message.type === 'agent-message' && message.data) {
          setLatestMessage(message.data);
          onAgentMessageUpdate?.(message.data);
          setLastUpdate(new Date());
        }
      });
    }
  }, [wsClient, isConnected, symbols, onSkillUpdate, onAgentMessageUpdate, onTickerUpdate]);

  useEffect(() => {
    const connectWebSocket = async () => {
      try {
        await wsClient.connect();
        setIsConnected(true);
      } catch (error) {
        console.error('WebSocket connection failed:', error);
        setIsConnected(false);
        setTimeout(connectWebSocket, 5000);
      }
    };

    connectWebSocket();

    return () => {
      wsClient.disconnect();
      setIsConnected(false);
    };
  }, [wsClient]);

  const sendSkill = useCallback(async (skill: {
    name: string;
    description?: string;
    content: string;
    source: string;
  }) => {
    try {
      const response = await api.createSkill(skill);
      return response;
    } catch (error) {
      console.error('Failed to create skill:', error);
      throw error;
    }
  }, []);

  const sendAgentMessage = useCallback(async (message: {
    role: string;
    content: string;
    source: string;
  }) => {
    try {
      const response = await api.logAgentMessage({ ...message, timestamp: new Date().toISOString() });
      return response;
    } catch (error) {
      console.error('Failed to log agent message:', error);
      throw error;
    }
  }, []);

  return {
    isConnected,
    lastUpdate,
    latestSkill,
    latestMessage,
    latestTickers,
    sendSkill,
    sendAgentMessage,
  };
}