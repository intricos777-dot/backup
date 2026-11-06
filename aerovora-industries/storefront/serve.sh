#!/usr/bin/env bash
# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
# Serve Aerovora storefront locally for preview
# URL: http://localhost:8080

cd "$(dirname "$0")/../storefront"

echo "=== Aerovora Storefront — Local Preview ==="
echo "URL: http://localhost:8080"
echo "Press Ctrl+C to stop"
echo ""

python3 -m http.server 8080
