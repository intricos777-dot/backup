<!-- Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work -->
# Chain of Custody

This repository preserves evidence of attempted or actual code theft from Intricos LLC private repositories.

## Entry Format

Each evidence entry should include:
- Timestamp (ISO 8601)
- Source repository and commit SHA
- Observed URL or distribution point
- Diff or copied code snippet
- Witness notes / automated detection source

## Integrity Verification

Run:
```bash
sha256sum -b evidence/* > hashes/sha256-manifest.txt
git add -A && git commit -m "evidence: add case files"
```
