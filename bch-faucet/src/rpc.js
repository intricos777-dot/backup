// Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
// Minimal BCHN JSON-RPC client over HTTP basic auth.
// No dependencies: Node's global fetch is enough.

export class RpcError extends Error {
  constructor(code, message) {
    super(`BCHN RPC ${code}: ${message}`);
    this.name = 'RpcError';
    this.code = code;
  }
}

export class BchNode {
  /**
   * @param {{url:string, user:string, password:string, timeoutMs?:number}} opts
   */
  constructor(opts) {
    if (!opts?.url) throw new Error('BchNode requires url');
    if (!opts?.user || !opts?.password) {
      throw new Error('BchNode requires RPC user and password (set BCH_RPC_USER / BCH_RPC_PASSWORD)');
    }
    this.url = opts.url;
    this.auth = Buffer.from(`${opts.user}:${opts.password}`).toString('base64');
    this.timeoutMs = opts.timeoutMs ?? 15000;
    this._id = 0;
  }

  async call(method, params = []) {
    const body = JSON.stringify({ jsonrpc: '1.0', id: `faucet-${++this._id}`, method, params });
    const ac = new AbortController();
    const timer = setTimeout(() => ac.abort(), this.timeoutMs);
    try {
      const res = await fetch(this.url, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          Authorization: `Basic ${this.auth}`,
        },
        body,
        signal: ac.signal,
      });
      if (!res.ok) {
        const text = await res.text().catch(() => '');
        throw new RpcError(res.status, `HTTP ${res.status} ${text.slice(0, 200)}`);
      }
      const json = await res.json();
      if (json.error) throw new RpcError(json.error.code ?? -1, json.error.message ?? 'unknown');
      return json.result;
    } finally {
      clearTimeout(timer);
    }
  }

  getBlockchainInfo() { return this.call('getblockchaininfo'); }
  getBalance(account = '*', minConf = 0) { return this.call('getbalance', [account, minConf]); }
  getNewAddress(label = 'faucet') { return this.call('getnewaddress', [label]); }
  getRawAddress(addr) { return this.call('getaddressinfo', [addr]); }
  listUnspent(minConf = 1, maxConf = 9999999, addresses = []) {
    return this.call('listunspent', [minConf, maxConf, addresses]);
  }
  sendToAddress(address, amount) { return this.call('sendtoaddress', [address, amount]); }
  sendMany(addressAmounts, minConf = 1, comment = 'faucet sweep') {
    return this.call('sendmany', ['', addressAmounts, minConf, [], comment]);
  }
  getTransaction(txid) { return this.call('gettransaction', [txid, true]); }
  generateToAddress(n, address) { return this.call('generatetoaddress', [n, address]); }
  uptime() { return this.call('getwalletinfo').then(() => this.call('getblockchaininfo')); }
}
