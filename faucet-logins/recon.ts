#!/usr/bin/env node
// Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
/**
 * Faucet signup recon — visits each site's register page with a real Chromium,
 * captures the form anatomy needed for signup.ts config.
 *
 * Usage: npx tsx recon.ts <siteConfigJsonPath>
 * Output: per-site JSON summary to stdout.
 */
import { chromium } from "playwright";
import { readFileSync } from "fs";

const SITES: any[] = JSON.parse(
  readFileSync(process.argv[2], "utf8")
).sites.filter((s: any) => s.status !== "blocked_skip" && s.status !== "success");

const UA =
  "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36";

async function probe(site: any) {
  const url = site.url + (site.signupPath || "");
  const browser = await chromium.launch({ headless: true });
  const ctx = await browser.newContext({ userAgent: UA, viewport: { width: 1366, height: 900 } });
  const page = await ctx.newPage();
  const out: any = {
    id: site.id,
    url,
    reachable: false,
    title: null,
    inputs: [],
    selects: [],
    checkboxes: [],
    iframes: [],
    captchaHint: null,
    buttons: [],
    statusNote: null,
  };

  try {
    await page.goto(url, { waitUntil: "domcontentloaded", timeout: 40000 });
    await page.waitForTimeout(4000);
    out.title = await page.title().catch(() => null);
    out.reachable = true;

    // Inputs (visible)
    const inputs = await page.locator("input").all();
    for (const el of inputs) {
      const type = await el.getAttribute("type").catch(() => null);
      const name = await el.getAttribute("name").catch(() => null);
      const id = await el.getAttribute("id").catch(() => null);
      const ph = await el.getAttribute("placeholder").catch(() => null);
      const vis = await el.isVisible().catch(() => false);
      if (!type || type !== "hidden") {
        out.inputs.push({ type, name, id, ph, visible: vis });
      }
    }

    // Selects
    for (const el of await page.locator("select").all()) {
      out.selects.push({
        name: await el.getAttribute("name").catch(() => null),
        id: await el.getAttribute("id").catch(() => null),
        opts:
          (await el.locator("option").count().catch(() => 0)) > 5
            ? "(many)"
            : await el.locator("option").allInnerTexts().catch(() => []),
      });
    }

    // Checkboxes
    const cbs = await page.locator('input[type="checkbox"], .filled-in, input[type="radio"]').all();
    for (const el of cbs) {
      out.checkboxes.push({
        name: await el.getAttribute("name").catch(() => null),
        id: await el.getAttribute("id").catch(() => null),
        checked: await el.isChecked().catch(() => null),
      });
    }

    // Buttons
    for (const el of await page.locator('button[type="submit"], input[type="submit"], button').all()) {
      const txt = (await el.innerText().catch(() => null))?.trim();
      if (txt && txt.length < 40) out.buttons.push(txt);
    }

    // Iframes (captcha / login widgets)
    for (const el of await page.locator("iframe").all()) {
      const src = await el.getAttribute("src").catch(() => null);
      if (src) out.iframes.push(src.slice(0, 120));
    }

    // Captcha hints in body text
    const body = ((await page.locator("body").innerText().catch(() => "")) || "").toLowerCase();
    const capMarkers = ["hcaptcha", "recaptcha", "captcha", "turnstile", "cloudflare", "verify you are human", "cf-challenge"];
    out.captchaHint = capMarkers.filter((m) => body.includes(m)).join(",") || null;
    // Detect cloudflare challenge
    const cfcHits = ["cf-challenge", "just a moment", "checking your browser", "cf-browser-verification"];
    for (const h of cfcHits) if (body.includes(h)) out.statusNote = `CLOUDFLARE_CHALLENGE (${h})`;
  } catch (e: any) {
    out.statusNote = `ERROR: ${String(e?.message || e)}`;
  }

  await browser.close();
  return out;
}

async function main() {
  for (const s of SITES) {
    const r = await probe(s);
    console.log(JSON.stringify(r));
  }
}
main().then(() => process.exit(0)).catch(e => { console.error(e); process.exit(1); });

