// Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
import http from "http";

const app = { ok: true, service: "lia-groq-bridge" };

const server = http.createServer((req, res) => {
  if (req.url === "/health") {
    res.writeHead(200, { "content-type": "application/json" });
    res.end(JSON.stringify(app));
  } else {
    res.writeHead(404).end("not found");
  }
});

const PORT = Number(process.env.PORT || 4125);
server.listen(PORT, () => console.log("lia-groq-bridge on", PORT));
