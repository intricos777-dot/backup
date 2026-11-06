#!/usr/bin/env node
// Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
import http from "node:http";
import fs from "node:fs";
import path from "node:path";
import url from "node:url";

const CONFIG_PATH = path.join(process.env.HOME, ".config", "lia-cli", "config.json");
const DEFAULT_PORT = 4126;

function loadConfig() {
  try {
    return JSON.parse(fs.readFileSync(CONFIG_PATH, "utf8"));
  } catch {
    return {};
  }
}

function saveConfig(cfg) {
  fs.mkdirSync(path.dirname(CONFIG_PATH), { recursive: true });
  fs.writeFileSync(CONFIG_PATH, JSON.stringify(cfg, null, 2));
}

const requestListeners = {
  async health(req, res) {
    res.writeHead(200, { "content-type": "application/json" });
    res.end(JSON.stringify({ ok: true, service: "lia-image-server" }));
  },

  async config(req, res, body) {
    const cfg = loadConfig();
    if (req.method === "GET") {
      res.writeHead(200, { "content-type": "application/json" });
      res.end(JSON.stringify({ image: cfg.image || null }));
      return;
    }
    let payload = body;
    if (!payload) {
      payload = await readBody(req);
    }
    const update = JSON.parse(payload);
    cfg.image = update.image || cfg.image || {};
    saveConfig(cfg);
    res.writeHead(200, { "content-type": "application/json" });
    res.end(JSON.stringify({ ok: true, image: cfg.image }));
  },

  async generate(req, res, body) {
    const cfg = loadConfig();
    const imageCfg = cfg.image || {};
    const provider = imageCfg.provider || process.env.LIA_IMAGE_PROVIDER || "placeholder";

    if (provider === "placeholder") {
      res.writeHead(200, { "content-type": "application/json" });
      res.end(JSON.stringify({ ok: true, provider: "placeholder", status: "placeholder_rendered" }));
      return;
    }

    // Generic passthrough for configured provider endpoints
    const endpoint = imageCfg.endpoint;
    if (!endpoint) {
      res.writeHead(500, { "content-type": "application/json" });
      res.end(JSON.stringify({ ok: false, error: "No image endpoint configured. Set image.endpoint in ~/.config/lia-cli/config.json" }));
      return;
    }

    try {
      const payload = JSON.parse(body || "{}");
      const apiRes = await fetch(endpoint, {
        method: "POST",
        headers: { "content-type": "application/json", ...(imageCfg.headers || {}) },
        body: JSON.stringify(payload),
      });
      const text = await apiRes.text();
      res.writeHead(apiRes.status, { "content-type": "application/json" });
      res.end(text);
    } catch (err) {
      res.writeHead(500, { "content-type": "application/json" });
      res.end(JSON.stringify({ ok: false, error: String(err) }));
    }
  },
};

function readBody(req) {
  return new Promise((resolve, reject) => {
    let data = "";
    req.setEncoding("utf8");
    req.on("data", (chunk) => (data += chunk));
    req.on("end", () => resolve(data));
    req.on("error", reject);
  });
}

const server = http.createServer(async (req, res) => {
  const parsed = url.parse(req.url || "/", true);
  const pathname = parsed.pathname || "/";
  const body = await readBody(req);

  res.setHeader("access-control-allow-origin", "*");
  if (pathname === "/health" && requestListeners.health) {
    await requestListeners.health(req, res);
  } else if (pathname === "/image/config" && requestListeners.config) {
    await requestListeners.config(req, res, body);
  } else if (pathname === "/image/generate" && requestListeners.generate) {
    await requestListeners.generate(req, res, body);
  } else {
    res.writeHead(404, { "content-type": "application/json" });
    res.end(JSON.stringify({ ok: false, error: "Not found" }));
  }
});

const port = process.env.LIA_IMAGE_PORT || DEFAULT_PORT;
server.listen(port, () => {
  console.log(`Lia image server on :${port}`);
});
