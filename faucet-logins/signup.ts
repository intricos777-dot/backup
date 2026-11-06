#!/usr/bin/env node
// Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
/**
 * signup.ts — run the config-driven signup batch.
 *
 * Usage:
 *   npx tsx signup.ts                        # run all pending sites (headless, checkbox captcha)
 *   npx tsx signup.ts --only firefaucet,faucetpay
 *   npx tsx signup.ts --heads                # headed (for manual captcha)
 *   npx tsx signup.ts --captcha manual       # headed + wait for human to solve captcha
 *   npx tsx signup.ts --dry-run              # fill fields, don't submit
 *
 * After the batch: updates sites.json statuses, saves sessions, and prints a
 * summary + instructions for user to complete email verification links.
 */
import { readFileSync, writeFileSync } from "fs";
import { runSignups, SignupOutcome } from "./lib/signup.js";
import { openCredentialStore } from "./lib/credential-store.js";

const args = process.argv.slice(2);
const opts: any = {
  sitesJsonPath: "sites.json",
  headless: true,
};
for (let i = 0; i < args.length; i++) {
  const a = args[i];
  if (a === "--only") opts.only = args[++i].split(",");
  else if (a === "--heads") opts.headless = false;
  else if (a === "--captcha") opts.captchaMode = args[++i];
  else if (a === "--dry-run") opts.dryRun = true;
  else if (a === "--sites") opts.sitesJsonPath = args[++i];
}

async function main() {
  const ledger = JSON.parse(readFileSync(opts.sitesJsonPath, "utf8"));
  const store = openCredentialStore();

  const startedAt = new Date().toISOString();
  console.log(`☿ Signup batch starting ${startedAt} — ${opts.dryRun ? "DRY-RUN (no submit)" : "LIVE"} — headless=${opts.headless} captcha=${opts.captchaMode || "checkbox"}`);
  console.log(`   targets: ${opts.only?.length ? opts.only.join(",") : "all pending with route"}`);

  const results: SignupOutcome[] = await runSignups(opts);

  if (opts.dryRun) {
    console.log(`\n=== DRY-RUN RESULTS (no ledger changes) ===`);
    for (const r of results) {
      console.log(`${r.siteId}: ${r.status} ${r.detail ? `(${r.detail})` : ""}`);
    }
    console.log(`Ledger untouched. Inspect sessions/ for browser profiles.`);
    return;
  }

  // Apply ledger updates
  for (const r of results) {
    const site = ledger.sites.find((s: any) => s.id === r.siteId);
    if (!site) continue;
    if (r.status === "success" || r.status === "email_pending") {
      site.status = r.status;
      site.note = r.detail || site.note || (r.status === "success" ? "signed up" : "verification email queued");
      // Seal credential if not already present (account exists either way)
      if (!store.get(site.id)?.password) {
        store.set({ faucetId: site.id, email: ledger.email, password: ledger.passwordWheel[site.variantIndex ?? 0] });
      }
    } else if (r.status === "captcha_blocked") {
      site.status = "captcha_blocked";
      site.note = r.detail || "captcha wall — needs solver or headed mode";
    } else if (r.status === "form_not_found") {
      site.status = "attempted";
      site.note = r.detail || "form not matched; verify selectors";
    } else if (r.status === "error") {
      site.status = "attempted";
      site.note = (site.note ? site.note + "; " : "") + r.detail;
    }
  }
  ledger.updatedAt = new Date().toISOString();
  writeFileSync(opts.sitesJsonPath, JSON.stringify(ledger, null, 2));

  // Report
  console.log(`\n=== BATCH RESULT ===`);
  const byStatus: Record<string, string[]> = {};
  for (const r of results) {
    (byStatus[r.status] = byStatus[r.status] || []).push(`${r.siteId}${r.detail ? ` (${r.detail})` : ""}`);
  }
  for (const [status, ids] of Object.entries(byStatus)) {
    console.log(`\n${status.toUpperCase()}:`);
    for (const id of ids) console.log(`  - ${id}`);
  }

  const pending = results.filter((r) => r.status === "email_pending" || r.status === "success");
  if (pending.length) {
    console.log(`\n🖁 ACTION NEEDED: complete these email verifications at intricos777@gmail.com, then run 'npx tsx signup.ts --only ${results.filter((r) => r.status === "email_pending").map((r) => r.siteId).join(",")}' or mark success per ledger.`);
  }
  console.log(`\nSession files saved under sessions/ (storage-*.json + profile-* dirs).`);
  console.log(`Ledger updated at ${ledger.updatedAt}. Commit sites.json + sessions (storage only) when ready.`);
}

main().catch((e) => {
  console.error(e);
  process.exit(1);
});
