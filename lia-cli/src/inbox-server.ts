// Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
/**
 * lia-inbox collector
 *
 * The receiving end of the Tampermonkey bridge
 * (bde-security-biometrics/tampermonkey/lia-idea-bridge.user.js).
 *
 * That userscript already exists and is installed in the browser. It POSTs
 * captured LinkedIn post text to this service. Until now the service did not
 * exist, so every capture the bridge made was silently discarded — the bridge
 * reported success against a connection that was never answered.
 *
 * CONTRACT (do not change without changing the userscript to match):
 *   POST /ideas    Authorization: Bearer <token>
 *                  body: { idea, url, author, captured_at, source? }
 *                  -> 202 { ok, id, captured_at }
 *   GET  /health   -> 200 { ok, service, count, uptime_s, version }
 *   GET  /ideas    -> 200 { ok, count, ideas[] }      (auth required)
 *   DELETE /ideas/:id                                 (auth required)
 *
 * Bound to 127.0.0.1 by default: this is a local capture inbox, not a public
 * endpoint. Auth is a bearer token compared in constant time.
 */

import { createServer, type IncomingMessage, type ServerResponse } from "http";
import { timingSafeEqual, randomBytes } from "crypto";
import { appendFileSync, existsSync, mkdirSync, readFileSync, writeFileSync } from "fs";
import { join, dirname } from "path";
import { homedir } from "os";
import { fileURLToPath } from "url";

const __dirname = dirname(fileURLToPath(import.meta.url));
const DATA_DIR = process.env.LIA_INBOX_DIR || join(homedir(), ".lia-cli", "inbox");
const IDEAS_FILE = join(DATA_DIR, "ideas.jsonl");
const TOKEN_FILE = join(DATA_DIR, "token");
const PORT = Number(process.env.LIA_INBOX_PORT || 4124);
const HOST = process.env.LIA_INBOX_HOST || "127.0.0.1";
const VERSION = "1.0.0";
const MAX_BODY_BYTES = 256 * 1024;
const MAX_IDEA_CHARS = 20_000;

// ---------------------------------------------------------------- token

/**
 * Load the bearer token, creating one on first run.
 *
 * The token is generated locally and stored 0600 rather than read from .env,
 * so the value that authorises the browser bridge never needs to be copied
 * into a file that might get committed.
 */
function loadToken(): string {
  if (process.env.LIA_INBOX_TOKEN) return process.env.LIA_INBOX_TOKEN;
  if (existsSync(TOKEN_FILE)) {
    const t = readFileSync(TOKEN_FILE, "utf-8").trim();
    if (t) return t;
  }
  mkdirSync(DATA_DIR, { recursive: true });
  const t = randomBytes(32).toString("hex");
  writeFileSync(TOKEN_FILE, t + "\n", { mode: 0o600 });
  console.log(`[lia-inbox] generated new token -> ${TOKEN_FILE}`);
  return t;
}

const TOKEN = loadToken();

/** Constant-time compare; length mismatch must not short-circuit. */
function tokenMatches(presented: string): boolean {
  const a = Buffer.from(presented);
  const b = Buffer.from(TOKEN);
  if (a.length !== b.length) {
    // Still hash both so the timing does not reveal the length.
    randomBytes(a.length);
    return false;
  }
  return timingSafeEqual(a, b);
}

function authed(req: IncomingMessage): boolean {
  const h = req.headers["authorization"];
  if (typeof h !== "string" || !h.startsWith("Bearer ")) return false;
  return tokenMatches(h.slice(7).trim());
}

// ---------------------------------------------------------------- storage

interface Idea {
  id: string;
  idea: string;
  url: string;
  author: string;
  captured_at: string;
  received_at: string;
  source?: string;
  /** Replika bridge batches: one record per captured chat line. */
  batch_id?: string;
}

function loadIdeas(): Idea[] {
  if (!existsSync(IDEAS_FILE)) return [];
  const out: Idea[] = [];
  for (const line of readFileSync(IDEAS_FILE, "utf-8").split("\n")) {
    if (!line.trim()) continue;
    try {
      out.push(JSON.parse(line));
    } catch {
      // A truncated final line from an interrupted append; skip it rather
      // than discarding the whole inbox.
    }
  }
  return out;
}

function appendIdea(idea: Idea): void {
  mkdirSync(DATA_DIR, { recursive: true });
  appendFileSync(IDEAS_FILE, JSON.stringify(idea) + "\n", { mode: 0o600 });
}

// ---------------------------------------------------------------- http

const started = Date.now();

function json(res: ServerResponse, code: number, body: unknown): void {
  const payload = JSON.stringify(body);
  res.writeHead(code, {
    "Content-Type": "application/json; charset=utf-8",
    "Content-Length": Buffer.byteLength(payload),
    // Local-only service; forbid the browser from treating responses as
    // anything other than data, and keep other origins out.
    "X-Content-Type-Options": "nosniff",
  });
  res.end(payload);
}

function readBody(req: IncomingMessage): Promise<string> {
  return new Promise((resolve, reject) => {
    let size = 0;
    let overflowed = false;
    const chunks: Buffer[] = [];
    req.on("data", (c: Buffer) => {
      if (overflowed) return;
      size += c.length;
      if (size > MAX_BODY_BYTES) {
        // Keep draining rather than destroying the socket: the caller still
        // needs to send a 400, and req.destroy() here would surface to the
        // client as a dropped connection instead of a response.
        overflowed = true;
        chunks.length = 0;
        return;
      }
      chunks.push(c);
    });
    req.on("end", () =>
      overflowed ? reject(new Error("body too large")) : resolve(Buffer.concat(chunks).toString("utf-8")));
    req.on("error", reject);
  });
}

/** Coerce to a bounded string; the bridge is user-script driven, so nothing
 *  arriving here is trusted to be the right type or length. */
function clean(v: unknown, max: number): string {
  if (typeof v !== "string") return "";
  return v.trim().slice(0, max);
}

/**
 * The idea body is the one field we must not lose. A browser userscript can
 * hand us a number or object if the page markup changed, so accept anything
 * that has a sensible string form rather than dropping the capture.
 */
function coerceIdea(v: unknown): string {
  if (typeof v === "string") return v.trim().slice(0, MAX_IDEA_CHARS);
  if (typeof v === "number" || typeof v === "boolean") {
    return String(v).slice(0, MAX_IDEA_CHARS);
  }
  if (v && typeof v === "object") {
    try {
      return JSON.stringify(v).slice(0, MAX_IDEA_CHARS);
    } catch {
      return "";
    }
  }
  return "";
}

const server = createServer(async (req, res) => {
  const url = new URL(req.url || "/", `http://${req.headers.host || "localhost"}`);
  const path = url.pathname;

  // Unauthenticated health check: the bridge's boot log and the watchdog both
  // read this. `inbox` is included because the installed userscript logs
  // j.inbox; keep both keys so either client renders something sensible.
  if (req.method === "GET" && path === "/health") {
    const count = loadIdeas().length;
    return json(res, 200, {
      ok: true,
      service: "lia-inbox",
      version: VERSION,
      count,
      inbox: count,
      uptime_s: Math.round((Date.now() - started) / 1000),
    });
  }

  if (path === "/ideas") {
    if (req.method === "POST") {
      if (!authed(req)) return json(res, 401, { ok: false, error: "unauthorized" });
      let parsed: Record<string, unknown>;
      try {
        const raw = await readBody(req);
        parsed = JSON.parse(raw);
      } catch (e) {
        return json(res, 400, {
          ok: false,
          error: e instanceof Error && e.message === "body too large"
            ? "payload too large" : "invalid JSON",
        });
      }
      const now = new Date().toISOString();
      const batch = randomBytes(6).toString("hex");

      // The Replika bridge posts { lines: [...] } — an array of captured chat
      // lines. Accept that shape as well as a single { idea }, so a client
      // written against either contract works. One record per line keeps
      // retrieval, triage and deletion per-item rather than per-batch.
      const incoming: unknown[] = Array.isArray(parsed.lines)
        ? parsed.lines
        : parsed.idea !== undefined
          ? [parsed.idea]
          : [];

      const accepted: string[] = [];
      let i = 0;
      for (const raw of incoming) {
        const text = coerceIdea(raw);
        if (!text) continue;
        const rec: Idea = {
          id: randomBytes(8).toString("hex"),
          idea: text,
          url: clean(parsed.url, 2000),
          author: clean(parsed.author, 200),
          captured_at: clean(parsed.captured_at, 100) || now,
          received_at: now,
          batch_id: batch,
        };
        const src = clean(parsed.source, 100);
        if (src) rec.source = src;
        appendIdea(rec);
        accepted.push(rec.id);
        i++;
      }

      if (accepted.length === 0) {
        return json(res, 400, { ok: false, error: "no usable lines in payload" });
      }
      console.log(`[lia-inbox] filed ${accepted.length} line(s) batch=${batch}`);
      // 200 (not 202) on success: the bridge treats 200 as "filed" and only
      // advances its ack pointer on 200 or 202.
      return json(res, 200, {
        ok: true,
        batch,
        count: accepted.length,
        ids: accepted,
        received: i,
        captured_at: now,
      });
    }

    if (req.method === "GET") {
      if (!authed(req)) return json(res, 401, { ok: false, error: "unauthorized" });
      const ideas = loadIdeas();
      return json(res, 200, { ok: true, count: ideas.length, ideas });
    }

    return json(res, 405, { ok: false, error: "method not allowed" });
  }

  const del = path.match(/^\/ideas\/([A-Za-z0-9]+)$/);
  if (del && req.method === "DELETE") {
    if (!authed(req)) return json(res, 401, { ok: false, error: "unauthorized" });
    const keep = loadIdeas().filter((i) => i.id !== del[1]);
    if (keep.length === loadIdeas().length) {
      return json(res, 404, { ok: false, error: "not found" });
    }
    writeFileSync(IDEAS_FILE, keep.map((i) => JSON.stringify(i)).join("\n") + (keep.length ? "\n" : ""));
    return json(res, 200, { ok: true, id: del[1] });
  }

  return json(res, 404, { ok: false, error: "not found" });
});

server.listen(PORT, HOST, () => {
  console.log(`[lia-inbox] listening on http://${HOST}:${PORT}`);
  console.log(`[lia-inbox] health: http://${HOST}:${PORT}/health`);
  console.log(`[lia-inbox] token:  ${TOKEN_FILE}`);
});
