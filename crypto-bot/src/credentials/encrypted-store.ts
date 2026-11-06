// Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
import { createCipheriv, createDecipheriv, randomBytes, scryptSync } from "crypto";
import { readFileSync, writeFileSync, existsSync, mkdirSync } from "fs";
import { dirname, join } from "path";
import { fileURLToPath } from "url";
import { logger } from "../config/default.js";

const __dirname = dirname(fileURLToPath(import.meta.url));
const STORE_DIR = join(__dirname, "../../.faucet-credentials");
const STORE_FILE = join(STORE_DIR, "store.enc");
const SALT_FILE = join(STORE_DIR, "salt.bin");

export interface FaucetCredential {
  faucetId: string;
  email: string;
  password?: string;
  apiKey?: string;
  apiSecret?: string;
  walletAddress?: string;
  twoFactorSecret?: string;
  metadata?: Record<string, string>;
  updatedAt: number;
}

class EncryptedStore {
  private key: Buffer | null = null;
  private initialized = false;

  private async ensureInitialized(): Promise<void> {
    if (this.initialized) return;
    
    const masterPassword = process.env.FAUCET_MASTER_PASSWORD;
    if (!masterPassword) {
      throw new Error("FAUCET_MASTER_PASSWORD not set in environment");
    }

    let salt: Buffer;
    if (existsSync(SALT_FILE)) {
      salt = readFileSync(SALT_FILE);
    } else {
      salt = randomBytes(32);
      if (!existsSync(STORE_DIR)) {
        mkdirSync(STORE_DIR, { recursive: true });
      }
      writeFileSync(SALT_FILE, salt);
    }

    this.key = scryptSync(masterPassword, salt, 32);
    this.initialized = true;
  }

  private encrypt(data: string): string {
    if (!this.key) throw new Error("Store not initialized");
    const iv = randomBytes(16);
    const cipher = createCipheriv("aes-256-gcm", this.key, iv);
    const encrypted = Buffer.concat([cipher.update(data, "utf8"), cipher.final()]);
    const authTag = cipher.getAuthTag();
    return Buffer.concat([iv, authTag, encrypted]).toString("base64");
  }

  private decrypt(encryptedData: string): string {
    if (!this.key) throw new Error("Store not initialized");
    const buf = Buffer.from(encryptedData, "base64");
    const iv = buf.subarray(0, 16);
    const authTag = buf.subarray(16, 32);
    const encrypted = buf.subarray(32);
    const decipher = createDecipheriv("aes-256-gcm", this.key, iv);
    decipher.setAuthTag(authTag);
    return Buffer.concat([decipher.update(encrypted), decipher.final()]).toString("utf8");
  }

  async load(): Promise<Record<string, FaucetCredential>> {
    await this.ensureInitialized();
    if (!existsSync(STORE_FILE)) return {};
    try {
      const encrypted = readFileSync(STORE_FILE, "utf8");
      const decrypted = this.decrypt(encrypted);
      return JSON.parse(decrypted);
    } catch (err) {
      logger.error(`Failed to load credential store: ${err}`);
      return {};
    }
  }

  async save(store: Record<string, FaucetCredential>): Promise<void> {
    await this.ensureInitialized();
    const encrypted = this.encrypt(JSON.stringify(store, null, 2));
    writeFileSync(STORE_FILE, encrypted);
  }

  async get(faucetId: string): Promise<FaucetCredential | null> {
    const store = await this.load();
    return store[faucetId] || null;
  }

  async set(credential: FaucetCredential): Promise<void> {
    const store = await this.load();
    store[credential.faucetId] = { ...credential, updatedAt: Date.now() };
    await this.save(store);
  }

  async delete(faucetId: string): Promise<void> {
    const store = await this.load();
    delete store[faucetId];
    await this.save(store);
  }

  async list(): Promise<FaucetCredential[]> {
    const store = await this.load();
    return Object.values(store);
  }
}

export const credentialStore = new EncryptedStore();