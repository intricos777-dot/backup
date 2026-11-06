// Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
import { clsx, type ClassValue } from 'clsx';
import { twMerge } from 'tailwind-merge';

export function cn(...inputs: ClassValue[]) {
  return twMerge(clsx(inputs));
}

export function formatCurrency(value: number, currency = 'USD', maximumFractionDigits?: number) {
  return new Intl.NumberFormat('en-US', {
    style: 'currency',
    currency,
    maximumFractionDigits: maximumFractionDigits ?? (value < 1 ? 6 : 2),
  }).format(value);
}

export function formatPercent(value: number) {
  const fixed = Math.abs(value) >= 1 ? 2 : 2;
  return `${value >= 0 ? '+' : '-'}${Math.abs(value).toFixed(fixed)}%`;
}

export function getPnlColor(value: number) {
  if (value > 0) return 'text-green-600 dark:text-green-400';
  if (value < 0) return 'text-red-600 dark:text-red-400';
  return 'text-muted-foreground';
}

export function getPnlBgColor(value: number) {
  if (value > 0) return 'bg-green-50 dark:bg-green-900/20 border-green-200 dark:border-green-800';
  if (value < 0) return 'bg-red-50 dark:bg-red-900/20 border-red-200 dark:border-red-800';
  return 'bg-muted/50 border-border';
}

// 🔧 Added missing utility functions used by burn and trading components

/**
 * Format a number with commas and optional decimal places
 * Used for displaying tokens, quantities, etc.
 */
export function formatNumber(
  value: number | string,
  options?: {
    decimals?: number;
    locale?: string;
  }
): string {
  const num = typeof value === 'string' ? parseFloat(value) : value;
  if (isNaN(num)) return '0';
  
  const decimals = options?.decimals ?? (Math.abs(num) >= 1000 ? 0 : 2);
  const locale = options?.locale ?? 'en-US';
  
  return new Intl.NumberFormat(locale, {
    minimumFractionDigits: decimals,
    maximumFractionDigits: decimals,
  }).format(num);
}

/**
 * Convert a timestamp to a human-readable "time ago" string
 */
export function timeAgo(timestamp: number | string): string {
  const date = typeof timestamp === 'string' ? new Date(timestamp).getTime() : timestamp;
  const now = Date.now();
  const diffMs = now - date;
  
  const seconds = Math.floor(diffMs / 1000);
  const minutes = Math.floor(seconds / 60);
  const hours = Math.floor(minutes / 60);
  const days = Math.floor(hours / 24);
  const weeks = Math.floor(days / 7);
  const months = Math.floor(days / 30);
  
  if (seconds < 0) return 'just now';
  if (seconds < 60) return `${seconds}s ago`;
  if (minutes < 60) return `${minutes}m ago`;
  if (hours < 24) return `${hours}h ago`;
  if (days < 7) return `${days}d ago`;
  if (weeks < 4) return `${weeks}w ago`;
  if (months < 12) return `${months}mo ago`;
  
  return `${Math.floor(months / 12)}y ago`;
}

/**
 * Format a date/time string
 */
export function formatDateTime(date: Date | number | string): string {
  const d = date instanceof Date ? date : new Date(date);
  return d.toLocaleString();
}

/**
 * Truncate a string with ellipsis if too long
 */
export function truncate(text: string, maxLength: number): string {
  if (text.length <= maxLength) return text;
  return text.slice(0, maxLength - 3) + '...';
}