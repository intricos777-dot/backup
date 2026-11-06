<!-- Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work -->
# NAT Traversal

Use UDP hole punch + peer exchange to attach nodes behind NAT.

Flow:
1. Local agent advertises reachable address
2. Remote agent sends UDP packet to advertised address
3. NAT mapping opens for return traffic
4. Encrypted channel established
