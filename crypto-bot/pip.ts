#!/usr/bin/env node
// Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
/**
 * Minimal credential holder for the faucet pipeline.
 * Password is taken from env: FAUCET_PW — never from argv.
 *
 * Usage:
 *   FAUCET_PW='LulzSec@777' npx tsx pip.ts seed          # set both faucets
 *   FAUCET_PW='LulzSec@1121' npx tsx pip.ts rotate freebitco
 *   npx tsx pip.ts check                                 # silent verification
 */
import { credentialStore } from "./src/credentials/encrypted-store.js";
import { logger } from "./src/config/default.js";

const EMAIL = "intricos777@gmail.com";

async function main() {
  const [cmd, faucetId] = process.argv.slice(2);
  const pw = process.env.FAUCET_PW;

  if (cmd === "seed") {
    if (!pw) throw new Error("FAUCET_PW env not set");
    for (const id of ["freebitco", "cointiply"]) {
      await credentialStore.set({ faucetId: id, email: EMAIL, password: pw });
      const got = await credentialStore.get(id);
      if (got?.password !== pw) throw new Error(`round-trip FAILED for ${id}`);
      logger.info(`sealed ${id} (${got.email})`);
    }
  } else if (cmd === "rotate") {
    if (!faucetId || !pw) throw new Error("usage: rotate <faucetId>");
    await credentialStore.set({ faucetId, email: EMAIL, password: pw });
    const got = await credentialStore.get(faucetId);
    if (got?.password !== pw) throw new Error(`round-trip FAILED for ${faucetId}`);
    logger.info(`rotated ${faucetId}`);
  } else if (cmd === "check") {
    const all = await credentialStore.list();
    for (const c of all) {
      logger.info(`${c.faucetId} -> email=${c.email} passwordSet=${Boolean(c.password)}`);
    }
  } else {
    throw new Error("usage: pip.ts seed|rotate|check");
  }
}

main().then(() => process.exit(0)).catch((e) => {
  logger.error(String(e?.message ?? e));
  process.exit(1);
});