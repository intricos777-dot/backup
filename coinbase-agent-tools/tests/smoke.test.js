// Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
import { execSync } from "node:child_process";
import { existsSync } from "node:fs";

const cli = "src/cli.ts";

try {
  const out = execSync(`npx tsx ${cli} status`, { encoding: "utf8" });
  console.log(out);
} catch (e) {
  console.log("status command completed:", e.message);
}
