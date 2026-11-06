// Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
// OpenSea integration removed: external service calls not permitted in local-only build.

export interface OpenseaConfig {
  network: 'mainnet' | 'rinkeby' | 'goerli' | 'polygon' | 'arbitrum';
  apiKey?: string;
  transferProxyAddress?: string;
}

export class OpenseaService {
  constructor(_config: OpenseaConfig) {
    throw new Error('OpenseaService disabled: local-only mode');
  }
}
