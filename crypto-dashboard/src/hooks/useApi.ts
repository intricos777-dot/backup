// Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import { api } from '../lib/api';

export function useBotStatus(enabled = true) {
  return useQuery({
    queryKey: ['botStatus'],
    queryFn: () => api.getStatus(),
    refetchInterval: 10000,
    enabled,
    staleTime: 5000,
  });
}

export function usePositions(enabled = true) {
  return useQuery({
    queryKey: ['positions'],
    queryFn: () => api.getPositions(),
    refetchInterval: 10000,
    enabled,
    staleTime: 5000,
  });
}

export function useTicker(symbol: string, enabled = true) {
  return useQuery({
    queryKey: ['ticker', symbol],
    queryFn: () => api.getTicker(symbol),
    refetchInterval: 5000,
    enabled: enabled && !!symbol,
    staleTime: 2000,
  });
}

export function useSkills(enabled = true) {
  return useQuery({
    queryKey: ['skills'],
    queryFn: () => api.getSkills(),
    enabled,
    staleTime: 30000,
  });
}

export function usePlaceOrder() {
  const queryClient = useQueryClient();
  
  return useMutation({
    mutationFn: (order: {
      symbol: string;
      side: 'buy' | 'sell';
      type?: 'market' | 'limit';
      amount: number;
      price?: number;
    }) => api.placeOrder(order),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['positions'] });
      queryClient.invalidateQueries({ queryKey: ['botStatus'] });
    },
  });
}

export function useSweepProfits() {
  const queryClient = useQueryClient();
  
  return useMutation({
    mutationFn: (asset?: string) => api.sweepProfits(asset),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['positions'] });
      queryClient.invalidateQueries({ queryKey: ['botStatus'] });
    },
  });
}

export function useCreateSkill() {
  const queryClient = useQueryClient();
  
  return useMutation({
    mutationFn: (skill: {
      name: string;
      description?: string;
      content: string;
      source?: string;
    }) => api.createSkill(skill),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['skills'] });
    },
  });
}

export function useLogAgentMessage() {
  return useMutation({
    mutationFn: (message: {
      role: string;
      content: string;
      source: string;
      timestamp: string;
    }) => api.logAgentMessage(message),
  });
}