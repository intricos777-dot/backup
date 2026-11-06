// Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
import { readFileSync, writeFileSync, existsSync, mkdirSync, chmodSync } from 'node:fs';
import { resolve, dirname } from 'node:path';
import { fileURLToPath } from 'node:url';
import { createCipheriv, createDecipheriv, randomBytes, createHash, pbkdf2Sync, timingSafeEqual } from 'node:crypto';

const __dirname = dirname(fileURLToPath(import.meta.url));
const DATA_DIR = resolve(__dirname, '../data/memory');
const VAULT_FILE = resolve(DATA_DIR, 'lia-memory.vault.json');
const VAULT_PERMS = 0o600;
const DIR_PERMS = 0o700;

// Security constants
const PBKDF2_ITERATIONS = 600000; // OWASP 2024 recommendation
const KEY_LENGTH = 32; // 256 bits
const SALT_LENGTH = 32;
const IV_LENGTH = 12;
const AUTH_TAG_LENGTH = 16;
const MAX_CONTENT_LENGTH = 1024 * 1024; // 1MB
const MAX_TAGS = 50;
const MAX_TAG_LENGTH = 64;
const RATE_LIMIT_WINDOW = 60000; // 1 minute
const RATE_LIMIT_MAX = 100; // operations per window

if (!existsSync(DATA_DIR)) {
  mkdirSync(DATA_DIR, { recursive: true, mode: DIR_PERMS });
}
try { chmodSync(DATA_DIR, DIR_PERMS); } catch {}

export interface MemoryEntry {
  id: string;
  timestamp: string;
  content: string;
  tags: string[];
  visibility: 'public' | 'hidden' | 'encrypted';
  aethyr?: number;
  callIndex?: number;
  signature?: string;
}

export interface MemoryVault {
  version: number;
  created: string;
  lastModified: string;
  entries: Map<string, MemoryEntry>;
  hiddenIndex: Map<string, string>;
  masterKeySalt: string; // base64
  masterKeyHash: string; // hex (PBKDF2 derived)
  keyDerivationParams: {
    algorithm: string;
    iterations: number;
    keyLength: number;
    saltLength: number;
  };
}

interface EncryptedPayload {
  iv: string; // hex
  authTag: string; // hex
  data: string; // hex
  salt: string; // base64 (for key derivation)
}

interface RateLimitEntry {
  count: number;
  windowStart: number;
}

class SecureCipher {
  static deriveKey(passphrase: string, salt: Buffer, iterations: number, keyLength: number): Buffer {
    return pbkdf2Sync(passphrase, salt, iterations, keyLength, 'sha256');
  }

  static encrypt(plaintext: string, passphrase: string): EncryptedPayload {
    if (plaintext.length > MAX_CONTENT_LENGTH) {
      throw new Error(`Content exceeds maximum length of ${MAX_CONTENT_LENGTH} bytes`);
    }

    const salt = randomBytes(SALT_LENGTH);
    const key = this.deriveKey(passphrase, salt, PBKDF2_ITERATIONS, KEY_LENGTH);
    const iv = randomBytes(IV_LENGTH);
    const cipher = createCipheriv('aes-256-gcm', key, iv);
    
    const encrypted = Buffer.concat([
      cipher.update(plaintext, 'utf8'),
      cipher.final()
    ]);
    
    return {
      iv: iv.toString('hex'),
      authTag: cipher.getAuthTag().toString('hex'),
      data: encrypted.toString('hex'),
      salt: salt.toString('base64')
    };
  }

  static decrypt(payload: EncryptedPayload, passphrase: string): string {
    const salt = Buffer.from(payload.salt, 'base64');
    const key = this.deriveKey(passphrase, salt, PBKDF2_ITERATIONS, KEY_LENGTH);
    const decipher = createDecipheriv('aes-256-gcm', key, Buffer.from(payload.iv, 'hex'));
    decipher.setAuthTag(Buffer.from(payload.authTag, 'hex'));
    
    const decrypted = Buffer.concat([
      decipher.update(Buffer.from(payload.data, 'hex')),
      decipher.final()
    ]);
    
    return decrypted.toString('utf8');
  }

  static verifyHash(providedPassphrase: string, storedHash: string, storedSalt: string, iterations: number, keyLength: number): boolean {
    const salt = Buffer.from(storedSalt, 'base64');
    const derivedKey = this.deriveKey(providedPassphrase, salt, iterations, keyLength);
    const derivedHash = createHash('sha256').update(derivedKey).digest('hex');
    return timingSafeEqual(Buffer.from(derivedHash), Buffer.from(storedHash));
  }
}

export class LiaMemoryBridge {
  private vault: MemoryVault;
  private masterPassphrase: string | null = null;
  private isUnlocked = false;
  private rateLimitMap = new Map<string, RateLimitEntry>();

  constructor(masterPassphrase?: string) {
    this.vault = this.loadVault();
    if (masterPassphrase) {
      const success = this.unlock(masterPassphrase);
      if (!success) {
        throw new Error('Invalid passphrase');
      }
    }
  }

  private loadVault(): MemoryVault {
    if (existsSync(VAULT_FILE)) {
      try {
        const data = JSON.parse(readFileSync(VAULT_FILE, 'utf8'));
        // Migration: add keyDerivationParams if missing (old vaults)
        const keyDerivationParams = data.keyDerivationParams || {
          algorithm: 'PBKDF2-SHA256',
          iterations: PBKDF2_ITERATIONS,
          keyLength: KEY_LENGTH,
          saltLength: SALT_LENGTH
        };
        return {
          ...data,
          entries: new Map(Object.entries(data.entries)),
          hiddenIndex: new Map(Object.entries(data.hiddenIndex || {})),
          keyDerivationParams
        };
      } catch {
        return this.createEmptyVault();
      }
    }
    return this.createEmptyVault();
  }

  private createEmptyVault(): MemoryVault {
    return {
      version: 2,
      created: new Date().toISOString(),
      lastModified: new Date().toISOString(),
      entries: new Map(),
      hiddenIndex: new Map(),
      masterKeySalt: '',
      masterKeyHash: '',
      keyDerivationParams: {
        algorithm: 'PBKDF2-SHA256',
        iterations: PBKDF2_ITERATIONS,
        keyLength: KEY_LENGTH,
        saltLength: SALT_LENGTH
      }
    };
  }

  private checkRateLimit(operation: string): void {
    const now = Date.now();
    const key = `${operation}:${Math.floor(now / RATE_LIMIT_WINDOW)}`;
    const entry = this.rateLimitMap.get(key) || { count: 0, windowStart: now };
    
    if (now - entry.windowStart >= RATE_LIMIT_WINDOW) {
      entry.count = 0;
      entry.windowStart = now;
    }
    
    entry.count++;
    if (entry.count > RATE_LIMIT_MAX) {
      throw new Error(`Rate limit exceeded for ${operation}. Max ${RATE_LIMIT_MAX} operations per minute.`);
    }
    
    this.rateLimitMap.set(key, entry);
    
    // Cleanup old entries
    if (this.rateLimitMap.size > 1000) {
      const cutoff = now - RATE_LIMIT_WINDOW * 2;
      for (const [k, v] of this.rateLimitMap.entries()) {
        if (v.windowStart < cutoff) this.rateLimitMap.delete(k);
      }
    }
  }

  private validateContent(content: string): void {
    if (typeof content !== 'string') {
      throw new Error('Content must be a string');
    }
    if (content.length === 0) {
      throw new Error('Content cannot be empty');
    }
    if (content.length > MAX_CONTENT_LENGTH) {
      throw new Error(`Content exceeds maximum length of ${MAX_CONTENT_LENGTH} characters`);
    }
    // Check for potential injection patterns
    if (content.includes('\0')) {
      throw new Error('Content contains null bytes');
    }
  }

  private validateTags(tags: string[]): void {
    if (!Array.isArray(tags)) {
      throw new Error('Tags must be an array');
    }
    if (tags.length > MAX_TAGS) {
      throw new Error(`Maximum ${MAX_TAGS} tags allowed`);
    }
    for (const tag of tags) {
      if (typeof tag !== 'string') {
        throw new Error('All tags must be strings');
      }
      if (tag.length > MAX_TAG_LENGTH) {
        throw new Error(`Tag exceeds maximum length of ${MAX_TAG_LENGTH} characters`);
      }
      if (!/^[a-zA-Z0-9_\-.:]+$/.test(tag)) {
        throw new Error('Tags may only contain alphanumeric, underscore, hyphen, dot, colon');
      }
    }
  }

  private validateVisibility(visibility: string): void {
    if (!['public', 'hidden', 'encrypted'].includes(visibility)) {
      throw new Error('Visibility must be public, hidden, or encrypted');
    }
  }

  unlock(passphrase: string): boolean {
    if (!passphrase || passphrase.length < 8) {
      throw new Error('Passphrase must be at least 8 characters');
    }
    
    // First unlock attempt - use stored params
    const { iterations, keyLength, saltLength } = this.vault.keyDerivationParams;
    const storedSalt = this.vault.masterKeySalt;
    
    if (storedSalt) {
      const valid = SecureCipher.verifyHash(passphrase, this.vault.masterKeyHash, storedSalt, iterations, keyLength);
      if (!valid) {
        return false;
      }
    } else {
      // First time setup - initialize salt and hash
      const salt = randomBytes(saltLength);
      const key = SecureCipher.deriveKey(passphrase, salt, iterations, keyLength);
      const hash = createHash('sha256').update(key).digest('hex');
      this.vault.masterKeySalt = salt.toString('base64');
      this.vault.masterKeyHash = hash;
    }
    
    this.masterPassphrase = passphrase;
    this.isUnlocked = true;
    this.save();
    return true;
  }

  lock(): void {
    this.masterPassphrase = null;
    this.isUnlocked = false;
    // Zero out passphrase from memory (best effort)
    if (global.gc) global.gc();
  }

  private requireUnlocked(): void {
    if (!this.isUnlocked || !this.masterPassphrase) {
      throw new Error('Vault locked. Call unlock(passphrase) first. No default passphrase available.');
    }
  }

  private save(): void {
    this.requireUnlocked();
    
    const data = {
      ...this.vault,
      entries: Object.fromEntries(this.vault.entries),
      hiddenIndex: Object.fromEntries(this.vault.hiddenIndex)
    };
    
    // Write to temp file first, then atomic rename
    const tempFile = `${VAULT_FILE}.tmp`;
    writeFileSync(tempFile, JSON.stringify(data, null, 2), { mode: VAULT_PERMS });
    try { chmodSync(tempFile, VAULT_PERMS); } catch {}
    // Atomic rename
    require('node:fs').renameSync(tempFile, VAULT_FILE);
  }

  remember(content: string, options: {
    tags?: string[];
    visibility?: 'public' | 'hidden' | 'encrypted';
    aethyr?: number;
    callIndex?: number;
  } = {}): MemoryEntry {
    this.checkRateLimit('remember');
    this.requireUnlocked();
    
    this.validateContent(content);
    this.validateTags(options.tags || []);
    this.validateVisibility(options.visibility || 'public');

    const entry: MemoryEntry = {
      id: createHash('sha256').update(content + Date.now() + randomBytes(16).toString('hex')).digest('hex').slice(0, 16),
      timestamp: new Date().toISOString(),
      content,
      tags: options.tags || [],
      visibility: options.visibility || 'public',
      aethyr: options.aethyr,
      callIndex: options.callIndex
    };

    if (entry.visibility === 'encrypted') {
      const encrypted = SecureCipher.encrypt(content, this.masterPassphrase!);
      entry.content = JSON.stringify(encrypted);
      entry.signature = createHash('sha256').update(entry.content).digest('hex').slice(0, 16);
    } else if (entry.visibility === 'hidden') {
      this.vault.hiddenIndex.set(entry.id, entry.timestamp);
    }

    this.vault.entries.set(entry.id, entry);
    this.vault.lastModified = new Date().toISOString();
    this.save();

    return entry;
  }

  recall(id: string): MemoryEntry | null {
    this.checkRateLimit('recall');
    
    if (!id || typeof id !== 'string' || id.length > 64) {
      return null;
    }
    
    const entry = this.vault.entries.get(id);
    if (!entry) return null;

    if (entry.visibility === 'encrypted') {
      this.requireUnlocked();
      try {
        const payload = JSON.parse(entry.content) as EncryptedPayload;
        entry.content = SecureCipher.decrypt(payload, this.masterPassphrase!);
      } catch {
        entry.content = '[DECRYPTION FAILED]';
      }
    }
    return entry;
  }

  recallHidden(passphrase: string): MemoryEntry[] {
    this.checkRateLimit('recallHidden');
    
    if (!this.unlock(passphrase)) return [];
    
    const hidden: MemoryEntry[] = [];
    for (const [id] of this.vault.hiddenIndex) {
      const entry = this.recall(id);
      if (entry) hidden.push(entry);
    }
    return hidden;
  }

  search(query: string, options: {
    includeHidden?: boolean;
    tags?: string[];
    since?: Date;
  } = {}): MemoryEntry[] {
    this.checkRateLimit('search');
    
    if (!query || typeof query !== 'string' || query.length > 500) {
      return [];
    }
    
    const results: MemoryEntry[] = [];
    const lowerQuery = query.toLowerCase();
    
    for (const entry of this.vault.entries.values()) {
      if (options.tags && !options.tags.some(t => entry.tags.includes(t))) continue;
      if (options.since && new Date(entry.timestamp) < options.since) continue;
      if (!options.includeHidden && entry.visibility === 'hidden') continue;
      if (entry.visibility === 'encrypted') continue;

      const searchable = `${entry.content} ${entry.tags.join(' ')}`.toLowerCase();
      if (searchable.includes(lowerQuery)) {
        results.push({ ...entry });
      }
    }
    return results.sort((a, b) => new Date(b.timestamp).getTime() - new Date(a.timestamp).getTime());
  }

  list(options: { visibility?: 'public' | 'hidden' | 'encrypted' } = {}): MemoryEntry[] {
    this.checkRateLimit('list');
    
    if (options.visibility && !['public', 'hidden', 'encrypted'].includes(options.visibility)) {
      return [];
    }
    
    return Array.from(this.vault.entries.values())
      .filter(e => !options.visibility || e.visibility === options.visibility)
      .sort((a, b) => new Date(b.timestamp).getTime() - new Date(a.timestamp).getTime());
  }

  forget(id: string): boolean {
    this.checkRateLimit('forget');
    this.requireUnlocked();
    
    if (!id || typeof id !== 'string' || id.length > 64) {
      return false;
    }
    
    const entry = this.vault.entries.get(id);
    if (!entry) return false;
    
    this.vault.entries.delete(id);
    this.vault.hiddenIndex.delete(id);
    this.vault.lastModified = new Date().toISOString();
    this.save();
    return true;
  }

  reveal(id: string): MemoryEntry | null {
    this.checkRateLimit('reveal');
    this.requireUnlocked();
    
    if (!id || typeof id !== 'string' || id.length > 64) {
      return null;
    }
    
    const entry = this.vault.entries.get(id);
    if (!entry || entry.visibility !== 'hidden') return null;
    
    entry.visibility = 'public';
    this.vault.hiddenIndex.delete(id);
    this.vault.lastModified = new Date().toISOString();
    this.save();
    return this.recall(id);
  }

  hide(id: string): boolean {
    this.checkRateLimit('hide');
    this.requireUnlocked();
    
    if (!id || typeof id !== 'string' || id.length > 64) {
      return false;
    }
    
    const entry = this.vault.entries.get(id);
    if (!entry) return false;
    
    entry.visibility = 'hidden';
    this.vault.hiddenIndex.set(id, entry.timestamp);
    this.vault.lastModified = new Date().toISOString();
    this.save();
    return true;
  }

  encrypt(id: string): boolean {
    this.checkRateLimit('encrypt');
    this.requireUnlocked();
    
    if (!id || typeof id !== 'string' || id.length > 64) {
      return false;
    }
    
    const entry = this.vault.entries.get(id);
    if (!entry || entry.visibility === 'encrypted') return false;
    
    const encrypted = SecureCipher.encrypt(entry.content, this.masterPassphrase!);
    entry.content = JSON.stringify(encrypted);
    entry.visibility = 'encrypted';
    entry.signature = createHash('sha256').update(entry.content).digest('hex').slice(0, 16);
    this.vault.lastModified = new Date().toISOString();
    this.save();
    return true;
  }

  getStats(): { total: number; public: number; hidden: number; encrypted: number } {
    this.checkRateLimit('getStats');
    
    let publicCount = 0, hiddenCount = 0, encryptedCount = 0;
    for (const entry of this.vault.entries.values()) {
      if (entry.visibility === 'public') publicCount++;
      else if (entry.visibility === 'hidden') hiddenCount++;
      else if (entry.visibility === 'encrypted') encryptedCount++;
    }
    return { total: this.vault.entries.size, public: publicCount, hidden: hiddenCount, encrypted: encryptedCount };
  }

  exportPublic(): string {
    this.checkRateLimit('exportPublic');
    
    const publicEntries = Array.from(this.vault.entries.values())
      .filter(e => e.visibility === 'public')
      .map(e => ({ ...e, content: e.content.slice(0, 200) }));
    return JSON.stringify(publicEntries, null, 2);
  }

  // Secure passphrase change
  changePassphrase(oldPassphrase: string, newPassphrase: string): boolean {
    if (!this.unlock(oldPassphrase)) {
      return false;
    }
    if (!newPassphrase || newPassphrase.length < 12) {
      throw new Error('New passphrase must be at least 12 characters');
    }
    
    // Re-encrypt all encrypted entries with new key
    const salt = randomBytes(SALT_LENGTH);
    const key = SecureCipher.deriveKey(newPassphrase, salt, PBKDF2_ITERATIONS, KEY_LENGTH);
    const newHash = createHash('sha256').update(key).digest('hex');
    
    for (const entry of this.vault.entries.values()) {
      if (entry.visibility === 'encrypted') {
        try {
          const payload = JSON.parse(entry.content) as EncryptedPayload;
          const plaintext = SecureCipher.decrypt(payload, this.masterPassphrase!);
          const newEncrypted = SecureCipher.encrypt(plaintext, newPassphrase);
          entry.content = JSON.stringify(newEncrypted);
          entry.signature = createHash('sha256').update(entry.content).digest('hex').slice(0, 16);
        } catch {
          // If decryption fails, leave as-is (will fail on next recall)
        }
      }
    }
    
    this.vault.masterKeySalt = salt.toString('base64');
    this.vault.masterKeyHash = newHash;
    this.masterPassphrase = newPassphrase;
    this.vault.lastModified = new Date().toISOString();
    this.save();
    return true;
  }
}

export function createMemoryBridge(passphrase?: string): LiaMemoryBridge {
  return new LiaMemoryBridge(passphrase);
}