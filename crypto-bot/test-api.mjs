// Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
import express from "express";
import ws from "ws";
const WebSocketServer = ws.Server;
import { loadConfig } from "./src/config/default.js";
import { CoinbaseExchange } from "./src/exchanges/coinbase.js";
import { CoinbaseSink } from "./src/sinks/coinbase.js";

const config = loadConfig();
const exchange = new CoinbaseExchange(config.coinbaseExchange);
const coinbase = new CoinbaseSink(config.coinbase);
await coinbase.init();

const app = express();
app.use(express.json());
app.get("/status", async (req, res) => {
  try {
    const balance = await exchange.fetchBalance();
    res.json({ status: "running", exchange: exchange.name(), balances: balance });
  } catch (err) {
    res.status(503).json({ status: "error", message: err.message });
  }
});

const server = app.listen(4123, "0.0.0.0", () => {
  console.log("Bot API server running on http://localhost:4123");
});

const wss = new WebSocketServer({ server, path: "/ws" });
console.log("WebSocketServer created");

server.on("error", (err) => console.error("Server error:", err));
server.on("listening", () => console.log("Server listening event"));