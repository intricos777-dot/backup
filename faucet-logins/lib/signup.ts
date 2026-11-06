#!/usr/bin/env node
// Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
/**
 * lib/signup.ts — config-driven heuristic Playwright signup robot.
 *
 * Reads sites.json; for each queued site launches a persistent browser profile
 * (user-data-dir kept under sessions/) so cookies persist, fills the register
 * form from recon selectors (with heuristic fallback), resolves the captcha via
 * lib/captcha.ts facade, submits, detects the outcome, and saves storage-state.
 *
 * Ledger statuses updated on completion; new credentials sealed into the
 * encrypted store (mirror committed separately by the operator/script).
 */
import { chromium, BrowserContext, Page } from "playwright";
import { existsSync, mkdirSync } from "fs";
import { join } from "path";
import { resolveCaptcha, waitForManual } from "./captcha.js";
import { openCredentialStore } from "./credential-store.js";

export interface SignupOutcome {
  siteId: string;
  status: "success" | "email_pending" | "captcha_blocked" | "form_not_found" | "error";
  detail?: string;
  savedSession?: boolean;
}

export interface SignupRunnerOptions {
  sitesJsonPath: string; // path to sites.json
  headless?: boolean; // default true
  only?: string[]; // restrict to these site ids
  captchaMode?: string; // checkbox|capsolver|2captcha|manual|abort
  sessionsDir?: string; // default ./sessions
  captchaTimeoutMs?: number;
  fillDelayMs?: number; // human-ish delay between keystrokes
  dryRun?: boolean; // fill fields but do NOT submit
}

const UA =
  "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36";

function humanDelay(min = 60, max = 220): Promise<void> {
  const ms = min + Math.random() * (max - min);
  return new Promise((r) => setTimeout(r, ms));
}

/** Human-like typing with per-char delay. */
async function typeHuman(page: Page, locatorKey: string, value: string): Promise<void> {
  const loc = page.locator(locatorKey).first();
  await loc.click();
  await loc.fill("");
  // small delay before typing
  await humanDelay(120, 300);
  for (const ch of value) {
    await loc.pressSequentially(ch, { delay: 30 + Math.random() * 60 });
    await humanDelay(5, 25);
  }
}

/** Heuristic field matching for recon fields that have dynamic/obfuscated selectors. */
async function fillField(
  page: Page,
  field: any,
  value: string,
  opts: { fillDelayMs?: number },
): Promise<boolean> {
  const candidates: string[] = [];
  if (field.sel) candidates.push(field.sel);
  if (field.name) candidates.push(`input[name="${field.name}"]`);
  if (field.id) candidates.push(`#${field.id}`);
  if (field.ph) candidates.push(`input[placeholder="${field.ph}"]`);
  // type-based loosest last
  if (field.type === "email") candidates.push("input[type=email]:visible");
  if (field.type === "password") candidates.push("input[type=password]:visible");

  for (const sel of candidates) {
    try {
      const loc = page.locator(sel).first();
      if ((await loc.count()) > 0 && (await loc.isVisible().catch(() => false))) {
        await typeHuman(page, sel, value);
        return true;
      }
    } catch {
      /* try next selector */
    }
  }
  return false;
}

async function fillSelect(page: Page, field: any, value: string): Promise<boolean> {
  const candidates = [field.sel, field.id ? `#${field.id}` : "", field.name ? `select[name="${field.name}"]` : ""].filter(Boolean);
  for (const sel of candidates) {
    try {
      const loc = page.locator(sel).first();
      if ((await loc.count()) > 0) {
        await loc.selectOption({ label: value }).catch(() => loc.selectOption(value));
        return true;
      }
    } catch {
      /* next */
    }
  }
  return false;
}

/** Click submit with a force-retry fallback for anti-bot overlay interceptions. */
async function clickSubmitRobust(submitBtn: any): Promise<void> {
  try {
    await submitBtn.click({ timeout: 8000, noWaitAfter: false });
  } catch {
    await submitBtn.click({ timeout: 8000, force: true });
  }
}

/** Best-effort detection of success after submitting a register form. */
async function detectSuccess(page: Page): Promise<SignupOutcome> {
  await page.waitForTimeout(6000);
  const body = ((await page.locator("body").innerText().catch(() => "")) || "").toLowerCase();
  const url = page.url();

  const successMarkers = [
    "registration successful",
    "account created",
    "welcome",
    "congratulations",
    "congrats",
    "sent a verification",
    "verify your email",
    "confirm your email",
    "activation email",
    "check your email",
    "email verification",
  ];
  const captchaMarkers = ["captcha", "hcaptcha", "recaptcha", "just a moment", "cloudflare", "verify you are human"];
  const errorMarkers = ["already registered", "email already", "username already", "registration failed", "invalid", "unknown error", "something went wrong", "not accepting registrations", "registrations from your country", "not available in your country", "not available in your region"];

  const frameUrls = page.frames().map((f) => f.url()).join(" ");
  const hasCaptcha = captchaMarkers.some((m) => body.includes(m) || /captcha/i.test(url + " " + frameUrls));
  const hitSuccess = successMarkers.some((m) => body.includes(m));
  const hitError = errorMarkers.some((m) => body.includes(m));

  if (hitSuccess) {
    // Distinguish email_pending (needs verification) from outright success
    if (/verify|verification|activation|confirm your email/.test(body)) {
      return { siteId: "", status: "email_pending", detail: "verification email required" };
    }
    return { siteId: "", status: "success", detail: "account created" };
  }
  if (hasCaptcha) {
    return { siteId: "", status: "captcha_blocked", detail: "captcha wall" };
  }
  if (hitError) {
    if (/already registered|email already|username already/.test(body)) {
      return { siteId: "", status: "success", detail: "account already exists" };
    }
    return { siteId: "", status: "error", detail: body.slice(0, 120) };
  }
  // Fallback: url changed to a dashboard
  if (/dashboard|home|account|wallet/i.test(url)) {
    return { siteId: "", status: "success", detail: `url now ${url}` };
  }
  return { siteId: "", status: "error", detail: "unknown outcome (no markers matched)" };
}

export async function runSignups(opts: SignupRunnerOptions): Promise<SignupOutcome[]> {
  const sitesJson = JSON.parse(await import("fs/promises").then((m) => m.readFile(opts.sitesJsonPath, "utf8")));
  const store = openCredentialStore();
  const email = sitesJson.email;
  const wheel = sitesJson.passwordWheel;
  const referrer = sitesJson.referrer;

  const results: SignupOutcome[] = [];
  const sessionsDir = join(process.cwd(), opts.sessionsDir || "sessions");
  if (!existsSync(sessionsDir)) mkdirSync(sessionsDir, { recursive: true });

  const targets = sitesJson.sites.filter(
    (s: any) =>
      s.status === "pending" &&
      // Allow sites with recon route; skip ones with no signup route unless a heuristic run is forced
      (!!s.signupPath || Boolean(opts.only?.includes(s.id))) &&
      (!opts.only || opts.only.includes(s.id))
  );

  for (const site of targets) {
    const userDataDir = join(sessionsDir, `profile-${site.id}`);
    const storagePath = join(sessionsDir, `storage-${site.id}.json`);
    if (!existsSync(userDataDir)) mkdirSync(userDataDir, { recursive: true });
    console.log(`  [signup] → ${site.id} (${site.url}${site.signupPath || ""})`);

    let ctx: BrowserContext;
    try {
      console.log(`    [launch] persistent context…`);
      ctx = await chromium.launchPersistentContext(userDataDir, {
        headless: opts.headless ?? true,
        userAgent: UA,
        viewport: { width: 1366, height: 900 },
        locale: "en-US",
        timezoneId: "America/New_York",
      });
    } catch (e: any) {
      results.push({ siteId: site.id, status: "error", detail: `launch failed: ${String(e?.message || e)}` });
      continue;
    }

    let page: Page;
    try {
      const pages = ctx.pages();
      page = pages.length ? pages[0] : await ctx.newPage();
      const siteKey = site.recon?.captcha?.siteKey ?? null;
      const route = site.signupPath || "";
      const url = site.url + route;
      console.log(`    [goto] ${url}`);
      await page.goto(url, { waitUntil: "domcontentloaded", timeout: 40000 });
      await page.waitForTimeout(3000);
      console.log(`    [loaded] title=«${(await page.title().catch(() => ""))?.slice(0, 60)}»`);

      // Derive the password for this site
      const cred = store.get(site.id);
      const password = cred?.password || wheel[site.variantIndex ?? 0];

      // Fill fields from recon (or heuristic)
      const fields: any[] = site.recon?.fields ?? [];
      const filled: string[] = [];

      // Email
      const emailField = fields.find((f: any) => f.key === "email");
      if (emailField) {
        // For email-first sites (onlyfaucet/rewardjoy) the email goes in a 'wallet' field
        const walletField = fields.find((f: any) => f.key === "wallet");
        const target = walletField || emailField;
        if (await fillField(page, target, email, opts)) filled.push("email/wallet");
        else {
          results.push({ siteId: site.id, status: "form_not_found", detail: "email field not found" });
          try { await ctx.close(); } catch {}
          continue;
        }
      }

      // Username
      const userField = fields.find((f: any) => f.key === "username");
      if (userField) {
        const username = referrer && !userField.optional ? (referrer + Math.floor(Math.random() * 9999)) : referrer;
        await fillField(page, userField, username, opts);
        filled.push("username");
      }

      // Password + confirm
      const passField = fields.find((f: any) => f.key === "password");
      if (passField) {
        await fillField(page, passField, password, opts);
        filled.push("password");
      }
      const confirmField = fields.find((f: any) => f.key === "password_confirm");
      if (confirmField) {
        await fillField(page, confirmField, password, opts);
        filled.push("password_confirm");
      }

      // Country select
      const countryField = fields.find((f: any) => f.key === "country");
      if (countryField) {
        await fillSelect(page, countryField, "United States");
        filled.push("country");
      }

      // Terms checkbox (optional)
      if (site.recon?.termsCheckbox) {
        try {
          const cb = page.locator(site.recon.termsCheckbox).first();
          if ((await cb.count()) > 0 && !(await cb.isChecked().catch(() => false))) await cb.check();
        } catch { /* ignore */ }
      }

      // Captcha
      const captchaCfg = { mode: opts.captchaMode || "checkbox" };
      await resolveCaptcha(page, captchaCfg, { siteKey, pageUrl: url });

      if (opts.dryRun) {
        results.push({ siteId: site.id, status: "error", detail: `dry-run filled fields: ${filled.join(", ")}` });
        try { await ctx.close(); } catch {}
        continue;
      }

      // Submit — retry with force if an overlay intercepts (some sites float an
      // anti-bot/cookie layer over the button).
      const submitBtn = page.locator('button[type="submit"], input[type="submit"], button:has-text("Create"), button:has-text("Register"), button:has-text("Sign up"), .btn-primary').first();
      try {
        if ((await submitBtn.count()) === 0) {
          results.push({ siteId: site.id, status: "form_not_found", detail: "submit button not found" });
          try { await ctx.close(); } catch {}
          continue;
        }
        await clickSubmitRobust(submitBtn);
      } catch (e: any) {
        results.push({ siteId: site.id, status: "error", detail: `submit failed: ${String(e?.message || e)}` });
        try { await ctx.close(); } catch {}
        continue;
      }

      // Manual / step-up loop: some sites gate captcha behind the FIRST submit
      // (reCAPTCHA v3 → step-up v2, hCaptcha challenge after reject). When in
      // manual mode, hand the browser to the human, wait for the challenge to
      // clear, then re-submit.
      if ((opts.captchaMode || "checkbox") === "manual") {
        for (let attempt = 0; attempt < 3; attempt++) {
          await page.waitForTimeout(5000);
          const bodySnap = ((await page.locator("body").innerText().catch(() => "")) || "").toLowerCase();
          const capFrames = page.frames().filter((f) => /captcha|recaptcha|hcaptcha|turnstile|challenges\.cloudflare/i.test(f.url()));
          const stepupSignals = /captcha|hcaptcha|recaptcha|verify you are human|please complete/.test(bodySnap);
          if (capFrames.length === 0 && !stepupSignals) break; // no challenge — done submitting
          console.log(`    [manual] step-up challenge detected — solve it in the window, then the bot re-submits (attempt ${attempt + 1})`);
          const ok = await waitForManual(page, 120_000);
          if (!ok) {
            console.log(`    [manual] challenge not cleared after 120s — giving up on ${site.id}`);
            break;
          }
          await clickSubmitRobust(submitBtn);
        }
      }

      const outcome = await detectSuccess(page);
      outcome.siteId = site.id;

      // Save session regardless (helps next run resume)
      try {
        await ctx.storageState({ path: storagePath });
        outcome.savedSession = true;
      } catch { /* non-fatal */ }

      results.push(outcome);
      try { await ctx.close(); } catch {}
    } catch (e: any) {
      try { await ctx.close(); } catch {}
      results.push({ siteId: site.id, status: "error", detail: String(e?.message || e) });
    }
  }
  return results;
}
