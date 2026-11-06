#!/usr/bin/env node
// Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
// Cointiply login probe — tries candidates from FAUCET_CANDIDATES (comma-sep)
// via env, with 45s pauses. Prints the winning number (or "none").
// Loads FAUCET_MASTER_PASSWORD from .env if not in env.
import { chromium } from "playwright";
import { readFileSync } from "fs";
import { parse } from "dotenv";

// Load .env
try {
  const env = parse(readFileSync(".env"));
  for (const [k, v] of Object.entries(env)) process.env[k] ??= v;
} catch {}

const candidates = (process.env.FAUCET_CANDIDATES || "").split(",").filter(Boolean);
if (!candidates.length) throw new Error("FAUCET_CANDIDATES not set");

const browser = await chromium.launch({ headless: true });
const ctx = await browser.newContext({
  userAgent:
    "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36",
});
const page = await ctx.newPage();
let winner: string | null = null;

for (let i = 0; i < candidates.length; i++) {
  const pw = candidates[i];
  try {
    await page.goto("https://cointiply.com/login", { waitUntil: "domcontentloaded", timeout: 40000 });
    await page.waitForTimeout(4000);

    // Find username/email field (try known selectors, fallback to first visible text/email input)
    let usernameField = null;
    for (const sel of [
      'input[name="username"]',
      'input[name="email"]',
      'input[type="email"]',
      'input[type="text"]',
    ]) {
      const loc = page.locator(sel).first();
      if ((await loc.count()) > 0) { usernameField = loc; break; }
    }

    let passwordField = null;
    for (const sel of ['input[type="password"]']) {
      const loc = page.locator(sel).first();
      if ((await loc.count()) > 0) { passwordField = loc; break; }
    }

    if (!usernameField || !passwordField) {
      const allInputs = await page.locator("input").count();
      console.log(`[${pw}] FORM NOT FOUND (${allInputs} total inputs)`);
    } else {
      await usernameField.fill("intricos777@gmail.com");
      await passwordField.fill(pw);
      const btn = page.locator('button[type="submit"], input[type="submit"], .login-button, .btn-primary').first();
      if ((await btn.count()) > 0) await btn.click();
      await page.waitForTimeout(7000);

      const loggedIn = (await page.locator(".user-menu, .dashboard-content, .user-balance, .nav-user, #logout").first().count()) > 0;
      const body = ((await page.locator("body").innerText().catch(() => "")) || "").toLowerCase();
      const markers = ["invalid", "incorrect", "wrong", "try again", "too many", "blocked", "hcaptcha", "captcha", "verify"];
      const hits = markers.filter((m) => body.includes(m));
      console.log(`[${pw}] loggedIn=${loggedIn ? "YES" : "NO"} markers=${hits.length ? hits.join(",") : "none"}`);
      if (loggedIn) { winner = pw; break; }
    }
  } catch (e: any) {
    console.log(`[${pw}] ERROR: ${String(e?.message || e)}`);
  }
  if (i < candidates.length - 1) await new Promise((r) => setTimeout(r, 45000));
}

console.log(`\nWINNER: ${winner ?? "none"}`);
await browser.close();
process.exit(0);