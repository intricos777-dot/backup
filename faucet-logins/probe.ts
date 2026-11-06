#!/usr/bin/env node
// Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
// Forensic probe of FaucetPay signup — what actually happens on submit?
// Intercepts the register POST, dumps response + final page state + screenshot.
import { chromium } from "playwright";

const EMAIL = "intricos777@gmail.com";
const PW = "LulzSec@1121";
const USER = "intricos777";

async function main() {
  const browser = await chromium.launch({ headless: true });
  const ctx = await browser.newContext({
    userAgent:
      "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36",
  });
  const page = await ctx.newPage();

  page.on("response", async (resp) => {
    const u = resp.url();
    if (u.includes("signup") || u.includes("register") || u.includes("user")) {
      let js = null;
      try { js = JSON.stringify(await resp.json()); } catch {}
      console.log(`[network] ${resp.status()} ${resp.request().method()} ${u.slice(0, 80)} ${js ? js.slice(0, 300) : ""}`);
    }
  });

  try {
    await page.goto("https://faucetpay.io/signup", { waitUntil: "domcontentloaded", timeout: 40000 });
    await page.waitForTimeout(3000);
    await page.locator("#email").fill(EMAIL);
    await page.locator("#username").fill(USER);
    await page.locator("#password").fill(PW);
    console.log("[filled] fields set; capturing pre-submit form actions");
    await page.waitForTimeout(1000);
    await page.locator('button[type="submit"], input[type="submit"]').first().click({ timeout: 5000 }).catch((e) => console.log("[click]", String(e).slice(0, 120)));
    await page.waitForTimeout(8000);
    const url = page.url();
    console.log(`[after] url=${url}`);
    const body = ((await page.locator("body").innerText().catch(() => "")) || "").replace(/\s+/g, " ").slice(0, 800);
    console.log(`[body] ${body}`);
    await page.screenshot({ path: "/tmp/opencode/faucetpay-after.png", fullPage: true });
    const frames = page.frames().map((f) => f.url()).filter((u) => /captcha|recaptcha|hcaptcha|turnstile/i.test(u));
    console.log(`[captchaFrames] ${frames.length ? frames.join(" | ") : "none"}`);
  } catch (e) {
    console.log("[error]", String(e?.message || e).slice(0, 300));
  }
  await browser.close();
}
main().catch((e) => { console.error(e); process.exit(1); });