// Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
import express from "express";
const app = express();
app.get("/health", (_, res) => res.json({ok:true, service:"himalaya-exchange"}));
app.listen(process.env.PORT || 4300, () => console.log("himalaya-exchange on", process.env.PORT || 4300));
export default app;
