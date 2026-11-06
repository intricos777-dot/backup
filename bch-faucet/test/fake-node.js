// Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
// In-memory fake BCHN JSON-RPC server, for tests and for a safe local demo.
// It is regtest-shaped: no real chain, no real funds, deterministic txids.

import { createServer } from 'node:http';

export class FakeBchNode {
  constructor(opts = {}) {
    this.balance = opts.balance ?? 0.05;
    this.chain = opts.chain ?? 'regtest';
    this.blocks = opts.blocks ?? 101;
    this.sent = [];
    this.calls = [];
    this.sockets = new Set();
    this.server = createServer((req, res) => this._handle(req, res));
    this.server.on('connection', (s) => {
      this.sockets.add(s);
      s.on('close', () => this.sockets.delete(s));
    });
    this.port = 0;
  }

  async listen() {
    await new Promise((r) => this.server.listen(0, '127.0.0.1', r));
    this.port = this.server.address().port;
    return this;
  }

  get url() {
    return `http://127.0.0.1:${this.port}/`;
  }

  async close() {
    for (const s of this.sockets) s.destroy();
    await new Promise((r) => this.server.close(r));
  }

  _handle(req, res) {
    let raw = '';
    req.on('data', (c) => (raw += c));
    req.on('end', () => {
      let body = {};
      try { body = JSON.parse(raw || '{}'); } catch {}
      const { method, id, params = [] } = body;
      this.calls.push(method);
      const send = (result) => {
        const out = JSON.stringify({ result, error: null, id });
        res.writeHead(200, { 'Content-Type': 'application/json' });
        res.end(out);
      };
      const fail = (code, message) => {
        res.writeHead(200, { 'Content-Type': 'application/json' });
        res.end(JSON.stringify({ result: null, error: { code, message }, id }));
      };

      switch (method) {
        case 'getblockchaininfo':
          return send({ chain: this.chain, blocks: this.blocks, headers: this.blocks });
        case 'getbalance':
          return send(this.balance);
        case 'getnewaddress':
          return send('bchreg:qqqqqqqkqkqkqkqkqkqkqkqkqkqkqkqkqkqkqqqqqqqqqqqqqqqqq9j7gt2');
        case 'listlabels':
          return send(this.calls.filter((c) => c === 'getnewaddress').length
            ? ['bchreg:qqqqqqqkqkqkqkqkqkqkqkqkqkqkqkqkqkqkqqqqqqqqqqqqqqq9j7gt2']
            : []);
        case 'getaddressinfo':
          return send({ address: params[0], ismine: true });
        case 'listunspent':
          return send([]);
        case 'getwalletinfo':
          return send({ balance: this.balance, txcount: this.sent.length });
        case 'estimatesmartfee':
          return send({ feerate: 0.0001, blocks: 1 });
        case 'sendtoaddress': {
          const [address, amount] = params;
          this.balance = Number((this.balance - amount).toFixed(8));
          const txid = 'f' + (this.sent.length + 1).toString(16).padStart(63, '0');
          this.sent.push({ address, amount, txid });
          return send(txid);
        }
        case 'gettransaction':
          return send({ txid: params[0], confirmations: 1, amount: 0 });
        default:
          return fail(-32601, `Method not found: ${method}`);
      }
    });
  }
}
