#!/usr/bin/env node
// Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
/**
 * lib/captcha.ts — captcha facade.
 *
 * Tiered resolution:
 *   1. checkbox-tap: click the hCaptcha/reCAPTCHA checkbox iframe if (cheaply)
 *      it passes, else fall through.
 *   2. solver service: CapSolver or 2captcha via paid API (CAPSOLVER_API_KEY /
 *      2CAPTCHA_API_KEY env). Only used when configured & funded.
 *   3. headed manual: launch headed, wait for the operator to solve, then resume.
 *
 * Returns true if the captcha was satisfied in-page (checked), false if blocked.
 */
import { Page, Frame } from "playwright";

export interface CaptchaSolverConfig {
  /** 'checkbox' | 'capsolver' | '2captcha' | 'manual' | 'abort' */
  mode: string;
}

async function detectCaptchaFrames(page: Page): Promise<Frame[]> {
  const frames: Frame[] = [];
  for (const f of page.frames()) {
    const url = f.url();
    if (/hcaptcha\.com\/captcha/.test(url)) frames.push(f);
    else if (/google\.com\/recaptcha\/api2\/(anchor|bframe)/.test(url)) frames.push(f);
    else if (/recaptcha\.net\/recaptcha/.test(url)) frames.push(f);
    else if (/challenges\.cloudflare/.test(url)) frames.push(f);
  }
  return frames;
}

/** Try to click the captcha checkbox in the iframe. Returns true if checkbox now checked. */
async function tryCheckboxTap(page: Page): Promise<boolean> {
  const frames = await detectCaptchaFrames(page);
  for (const f of frames) {
    // hCaptcha checkbox
    if (/hcaptcha\.com\/captcha/.test(f.url())) {
      try {
        const box = f.locator('#checkbox, .checkbox-holder, #checkbox-wrapper');
        if ((await box.count()) > 0) {
          await box.first().click({ timeout: 4000 });
          await page.waitForTimeout(2500);
        }
        // hcaptcha: if unchecked still, there may be a challenge
        const checked = await f.locator('#checkbox').getAttribute('aria-checked').catch(() => null);
        if (checked === 'true') return true;
      } catch { /* keep going */ }
    }
    // reCAPTCHA v2 checkbox
    else if (/recaptcha\/api2\/(anchor|bframe)/.test(f.url())) {
      try {
        const box = f.locator('.recaptcha-checkbox-checkmark, #recaptcha-anchor');
        if ((await box.count()) > 0) {
          await box.first().click({ timeout: 4000 });
          await page.waitForTimeout(2000);
        }
        const checked = await f.locator('#recaptcha-anchor').getAttribute('aria-checked').catch(() => null);
        if (checked === 'true') return true;
      } catch { /* keep going */ }
    }
  }
  return false;
}

async function solveWith2Captcha(
  page: Page,
  apiKey: string,
  siteKey: string | null,
  pageUrl: string,
): Promise<boolean> {
  if (!siteKey) return false;
  const base = "https://2captcha.com/in.php";
  const params = new URLSearchParams({
    key: apiKey,
    method: "userrecaptcha",
    googlekey: siteKey,
    pageurl: pageUrl,
    json: "1",
  });
  const init = await fetch(`${base}?${params}`).then((r) => r.json());
  if (!init?.status) return false;
  const id = init.request;
  // poll every 5s up to 90s
  for (let i = 0; i < 18; i++) {
    await new Promise((r) => setTimeout(r, 5000));
    const res = await fetch(`https://2captcha.com/res.php?key=${apiKey}&action=get&id=${id}&json=1`).then((r) => r.json());
    if (res?.status === 1) {
      await page.evaluate((token) => {
        document.querySelector("textarea[name=g-recaptcha-response], textarea[id=g-recaptcha-response]") &&
          ((document.querySelector("textarea[name=g-recaptcha-response], textarea[id=g-recaptcha-response]") as HTMLTextAreaElement).value = token as string);
        // eslint-disable-next-line no-undef
        (window as any).grecaptcha && document.dispatchEvent(new Event("g-recaptcha-callback"));
      }, res.request);
      return true;
    }
    if (res?.status !== 0) return false;
  }
  return false;
}

async function solveWithCapSolver(
  page: Page,
  apiKey: string,
  siteKey: string | null,
  pageUrl: string,
): Promise<boolean> {
  if (!siteKey) return false;
  const createTask = await fetch("https://api.capsolver.com/createTask", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      clientKey: apiKey,
      task: {
        type: "ReCaptchaV2TaskProxyLess",
        websiteURL: pageUrl,
        websiteKey: siteKey,
      },
    }),
  }).then((r) => r.json());
  const taskId = createTask?.taskId;
  if (!taskId) return false;
  for (let i = 0; i < 18; i++) {
    await new Promise((r) => setTimeout(r, 5000));
    const res = await fetch("https://api.capsolver.com/getTaskResult", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ clientKey: apiKey, taskId }),
    }).then((r) => r.json());
    if (res?.status === "ready" && res?.solution?.gRecaptchaResponse) {
      await page.evaluate(
        (token) => {
          const el = document.querySelector(
            "textarea[name=g-recaptcha-response], textarea[id=g-recaptcha-response]"
          ) as HTMLTextAreaElement | null;
          if (el) el.value = token as string;
          document.dispatchEvent(new Event("g-recaptcha-callback"));
        },
        res.solution.gRecaptchaResponse
      );
      return true;
    }
    if (res?.status === "failed") return false;
  }
  return false;
}

async function waitForManual(page: Page, timeoutMs: number): Promise<boolean> {
  const deadline = Date.now() + timeoutMs;
  while (Date.now() < deadline) {
    const frames = await detectCaptchaFrames(page);
    // If NO captcha frame of any kind is present, there is nothing to solve.
    if (frames.length === 0) return true;
    let satisfied = false;
    let pendingChallenge = false;
    for (const f of frames) {
      if (/hcaptcha\.com\/captcha/.test(f.url())) {
        pendingChallenge = true;
        satisfied ||= (await f.locator('#checkbox').getAttribute('aria-checked').catch(() => null)) === 'true';
      } else if (/recaptcha/.test(f.url())) {
        pendingChallenge = true;
        satisfied ||= (await f.locator('#recaptcha-anchor').getAttribute('aria-checked').catch(() => null)) === 'true';
      } else if (/challenges\.cloudflare/.test(f.url())) {
        satisfied ||= true; // CF challenge auto-clears on success
      }
    }
    if (satisfied) return true;
    if (pendingChallenge) {
      // still waiting on a human — keep polling
    }
    await page.waitForTimeout(2500);
  }
  return false;
}

export { waitForManual };

export async function resolveCaptcha(
  page: Page,
  cfg: CaptchaSolverConfig,
  opts: { siteKey?: string | null; pageUrl?: string } = {},
): Promise<boolean> {
  const mode = cfg.mode;
  if (mode === "checkbox") {
    return tryCheckboxTap(page);
  }
  if (mode === "capsolver") {
    const key = process.env.CAPSOLVER_API_KEY;
    if (!key) return tryCheckboxTap(page);
    const ok = await solveWithCapSolver(page, key, opts.siteKey ?? null, opts.pageUrl ?? page.url());
    return ok || tryCheckboxTap(page);
  }
  if (mode === "2captcha") {
    const key = process.env.TWOCAPTCHA_API_KEY;
    if (!key) return tryCheckboxTap(page);
    const ok = await solveWith2Captcha(page, key, opts.siteKey ?? null, opts.pageUrl ?? page.url());
    return ok || tryCheckboxTap(page);
  }
  if (mode === "manual") {
    console.log(`[captcha] Headed manual mode — solve in the browser window (timeout 120s).`);
    return waitForManual(page, 120_000);
  }
  // abort
  return tryCheckboxTap(page);
}
