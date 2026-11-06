// Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
// Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
// Licensed under Living Sin Proprietary License (LSPL-1.0)
// See LICENSE file for details.
//
// opencode-secret-guard — redact credential material from tool/assistant output
// and block tool calls that target secret-bearing files.
//
// Install: copy to ~/.config/opencode/plugin/secret-guard.js (install.sh does this).
// Disable temporarily: OPENCODE_SECRET_GUARD=off opencode

const VALUE_RULES = [
  {
    name: "private-key",
    re: /-----BEGIN [A-Z0-9 ]*PRIVATE KEY-----[\s\S]{0,20000}?-----END [A-Z0-9 ]*PRIVATE KEY-----/g,
    replacement: () => "[REDACTED:private-key]",
  },
  {
    name: "github-fine-grained",
    re: /github_pat_[A-Za-z0-9_]{22,255}/g,
    replacement: () => "[REDACTED:github-fine-grained-token]",
  },
  {
    name: "github-classic",
    re: /gh[pousr]_[A-Za-z0-9]{36,}/g,
    replacement: () => "[REDACTED:github-token]",
  },
  {
    name: "anthropic",
    re: /sk-ant-[A-Za-z0-9_-]{20,}/g,
    replacement: () => "[REDACTED:anthropic-key]",
  },
  {
    name: "openai",
    re: /sk-(?:proj-)?[A-Za-z0-9_-]{20,}/g,
    replacement: () => "[REDACTED:openai-key]",
  },
  {
    name: "slack",
    re: /xox[baprs]-[A-Za-z0-9-]{10,}/g,
    replacement: () => "[REDACTED:slack-token]",
  },
  {
    name: "aws-access-key",
    re: /(?:AKIA|ASIA)[0-9A-Z]{16}/g,
    replacement: () => "[REDACTED:aws-access-key]",
  },
  {
    name: "google-api-key",
    re: /AIza[0-9A-Za-z_-]{35}/g,
    replacement: () => "[REDACTED:google-api-key]",
  },
  {
    name: "bearer-token",
    re: /(Authorization\s*:\s*Bearer\s+)\S+/gi,
    replacement: (_m, prefix) => `${prefix}[REDACTED:bearer-token]`,
  },
  {
    name: "assigned-secret",
    re: /(["']?(?:api[_-]?key|access[_-]?token|auth[_-]?token|secret|password|passwd|pwd|token)["']?\s*[:=]\s*["']?)([A-Za-z0-9_\-.\/+=]{16,})/gi,
    replacement: (_m, prefix) => `${prefix}[REDACTED:secret-value]`,
  },
];

const SECRET_PATH = /(?:^|[\/\s"'=:@])(?:tokens?[^\/\s"'=:]*\.txt|tokens?\.txt|\.env(?:\.[^\/\s"'=]+)?|id_(?:rsa|ed25519|ecdsa|dsa)(?:\.pub)?|[^\/\s"'=:]+\.(?:pem|key|p12|pfx|jks|keystore)|\.git-credentials|\.netrc|\.npmrc|\.pypirc|credentials?\.(?:json|ya?ml|txt)|secrets?\.(?:json|ya?ml|conf|cfg|txt)|tokens?\.(?:json|ya?ml|conf|cfg))(?=$|[\s"'\/])/i;

const DESTRUCTIVE_ONLY = /^\s*(?:shred|rm|unlink|truncate|srm)\b[^|;&><`$\n]*$/;

function redactText(text) {
  if (typeof text !== "string" || text.length === 0) return { text, hits: [] };
  let out = text;
  const hits = [];
  for (const rule of VALUE_RULES) {
    out = out.replace(rule.re, (...args) => {
      hits.push(rule.name);
      return typeof rule.replacement === "function" ? rule.replacement(...args) : "[REDACTED]";
    });
  }
  return { text: out, hits };
}

function redactDeep(value, state, depth = 0) {
  if (typeof value === "string") {
    if (state.budget <= 0) return value;
    state.budget -= value.length;
    const result = redactText(value);
    for (const hit of result.hits) state.hits.add(hit);
    return result.text;
  }
  if (depth >= 8 || value === null || typeof value !== "object") return value;
  if (state.seen.has(value)) return value;
  state.seen.add(value);
  if (Array.isArray(value)) {
    for (let i = 0; i < value.length; i++) value[i] = redactDeep(value[i], state, depth + 1);
    return value;
  }
  for (const key of Object.keys(value)) value[key] = redactDeep(value[key], state, depth + 1);
  return value;
}

function collectStrings(value, out, depth = 0, seen = new Set()) {
  if (typeof value === "string") {
    out.push(value);
    return out;
  }
  if (depth >= 8 || value === null || typeof value !== "object") return out;
  if (seen.has(value)) return out;
  seen.add(value);
  if (Array.isArray(value)) {
    for (const item of value) collectStrings(item, out, depth + 1, seen);
    return out;
  }
  for (const key of Object.keys(value)) collectStrings(value[key], out, depth + 1, seen);
  return out;
}

function containsSecretValue(strings) {
  for (const text of strings) {
    for (const rule of VALUE_RULES) {
      const re = new RegExp(rule.re.source, rule.re.flags);
      if (re.test(text)) return true;
    }
  }
  return false;
}

function containsSecretPath(strings) {
  return strings.some((text) => SECRET_PATH.test(text));
}

function block(message) {
  throw new Error(`secret-guard blocked: ${message}`);
}

export default async function secretGuard() {
  const disabled = globalThis.process?.env?.OPENCODE_SECRET_GUARD === "off";
  if (disabled) return {};

  return {
    "tool.execute.before": async (input, output) => {
      const strings = collectStrings(output?.args ?? {});
      if (containsSecretValue(strings)) {
        block("credential material in tool arguments. Use KWallet/vault and never place secrets in commands.");
      }
      if (input.tool === "read" && containsSecretPath(strings)) {
        block("this read targets a secret-bearing file. Ask the owner to handle it or use the vault.");
      }
      if (input.tool === "grep" && containsSecretPath(strings)) {
        block("this grep targets a secret-bearing file. Ask the owner to handle it or use the vault.");
      }
      if (input.tool === "bash") {
        const commands = strings.filter((s) => typeof s === "string");
        const target = commands.find((s) => SECRET_PATH.test(s));
        if (target && !DESTRUCTIVE_ONLY.test(target)) {
          block("this shell command targets a secret-bearing file. Only removal commands are allowed.");
        }
      }
    },

    "tool.execute.after": async (input, output) => {
      if (!output) return;
      const state = { hits: new Set(), seen: new Set(), budget: 2_000_000 };
      if (typeof output.output === "string") output.output = redactDeep(output.output, state);
      if (typeof output.title === "string") output.title = redactDeep(output.title, state);
      if (output.metadata) output.metadata = redactDeep(output.metadata, state);
      if (state.hits.size && globalThis.process?.env?.OPENCODE_SECRET_GUARD_LOG === "1") {
        console.warn(`[secret-guard] redacted ${[...state.hits].join(",")} in ${input.tool}`);
      }
    },

    "experimental.text.complete": async (_input, output) => {
      if (typeof output?.text !== "string") return;
      const result = redactText(output.text);
      if (result.hits.length) output.text = result.text;
    },

    "permission.ask": async (input, output) => {
      const strings = collectStrings(input ?? {});
      if (containsSecretValue(strings) || containsSecretPath(strings)) output.status = "deny";
    },
  };
}
