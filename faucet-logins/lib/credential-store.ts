#!/usr/bin/env node
// Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
/**
 * lib/credential-store.ts — AES-256-GCM mirror reader.
 *
 * Operates on the mirrored ciphertext committed to this repo
 * (`.faucet-credentials/store.enc` + `salt.bin`), using the *exact* same
 * format as crypto-bot's `src/credentials/encrypted-store.ts`:
 *
 *   key = scrypt(masterPassword, salt, 32)
 *   payload = base64( iv(16) || authTag(16) || ciphertext )
 *
 * The master password is read from FAUCET_MASTER_PASSWORD env (never argv,
 * never git). Optional recursion into a neighbor crypto-bot checkout via
 * CRYPTO_BOT_DIR for the org/read script.
 */
import {
  createDecipheriv,
  createCipheriv,
  randomBytes,
  scryptSync,
} from "crypto";
import { existsSync, readFileSync, writeFileSync } from "fs";
import { join } from "path";

export interface FaucetCredential {
  faucetId: string;
  email?: string;
  password?: string;
  apiKey?: string;
  apiSecret?: string;
  walletAddress?: string;
  twoFactorSecret?: string;
  metadata?: Record<string, string>;
  updatedAt?: number;
}

export interface CredentialStoreOptions {
  storeDir?: string; // default: this repo's .faucet-credentials
  masterPassword?: string; // default: env FAUCET_MASTER_PASSWORD
}

const DEFAULT_STORE_DIR = join(process.cwd(), ".faucet-credentials");

function deriveKey(masterPassword: string, saltPath: string, storeDir: string): Buffer {
  let salt: Buffer;
  if (existsSync(saltPath)) {
    salt = readFileSync(saltPath);
  } else {
    salt = randomBytes(32);
    writeFileSync(saltPath, salt);
  }
  if (salt.length !== 32) {
    // tolerate legacy 16-byte salts too
  }
  return scryptSync(masterPassword, salt, 32);
}

function encrypt(key: Buffer, data: string): string {
  const iv = randomBytes(16);
  const cipher = createCipheriv("aes-256-gcm", key, iv);
  const enc = Buffer.concat([cipher.update(data, "utf8"), cipher.final()]);
  const tag = cipher.getAuthTag();
  return Buffer.concat([iv, tag, enc]).toString("base64");
}

function decrypt(key: Buffer, b64: string): string {
  const buf = Buffer.from(b64, "base64");
  const iv = buf.subarray(0, 16);
  const tag = buf.subarray(16, 32);
  const enc = buf.subarray(32);
  const decipher = createDecipheriv("aes-256-gcm", key, iv);
  decipher.setAuthTag(tag);
  return Buffer.concat([decipher.update(enc), decipher.final()]).toString("utf8");
}

export function openCredentialStore(opts: CredentialStoreOptions = {}) {
  const storeDir = opts.storeDir ?? DEFAULT_STORE_DIR;
  const storeFile = join(storeDir, "store.enc");
  const saltFile = join(storeDir, "salt.bin");
  const masterPassword = opts.masterPassword ?? process.env.FAUCET_MASTER_PASSWORD;
  if (!masterPassword) {
    throw new Error("FAUCET_MASTER_PASSWORD not set (env) and no opts.masterPassword provided");
  }

  const key = deriveKey(masterPassword, saltFile, storeDir);

  function load(): Record<string, FaucetCredential> {
    if (!existsSync(storeFile)) return {};
    try {
      return JSON.parse(decrypt(key, readFileSync(storeFile, "utf8")));
    } catch {
      return {};
    }
  }

  return {
    storeDir,
    get(faucetId: string): FaucetCredential | null {
      return load()[faucetId] ?? null;
    },
    list(): FaucetCredential[] {
      return Object.values(load());
    },
    set(cred: FaucetCredential): void {
      const store = load();
      store[cred.faucetId] = { ...cred, updatedAt: Date.now() };
      writeFileSync(storeFile, encrypt(key, JSON.stringify(store, null, 2)));
    },
    /** Resolve a usable password for a site: explicit credential if sealed, else
     *  pick from the password wheel at variantIndex (never stored here). */
    resolvePasswordFor(site: any): string {
      const cred = load()[site.id];
      if (cred?.password) return cred.password;
      const wheel: string[] = site.passwordWheel ?? [];
      const idx = site.variantIndex ?? 0;
      return wheel[idx] ?? "";
    },
  };
}

export type CredentialStore = ReturnType<typeof openCredentialStore>;
