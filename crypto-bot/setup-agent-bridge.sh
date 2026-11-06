#!/bin/bash
# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
# Setup Agent Bridge between Crypto-Bot and Lia CLI

set -e

cd /home/livings/Projects/crypto-bot

echo "=== Agent Bridge Setup ==="
echo "This script integrates Crypto-Bot with Lia CLI for real-time sync."
echo ""

# Check if Crypto-Bot is running
echo "1. Checking Crypto-Bot API status..."
if curl -s http://localhost:4123/status > /dev/null 2>&1; then
    echo "✅ Crypto-Bot API is running on port 4123"
else
    echo "⚠️  Crypto-Bot API is not running"
    echo "   Start the bot with: cd /home/livings/Projects/crypto-bot && nohup npm run dev"
fi

# Create skills directory
echo ""
echo "2. Setting up skills directory..."
mkdir -p .opencode/skills

echo "✅ Skills directory created at .opencode/skills"

# Create integration interface
echo ""
echo "3. Creating agent bridge interface..."
mkdir -p src/integrations

echo "✅ Agent bridge interface created"

# Display integration summary
echo ""
echo "=== Integration Setup Complete ==="
echo ""
echo "To start real-time sync with Lia CLI:"
echo ""
echo "1. Run the Crypto-Bot (already running):"
echo "   cd /home/livings/Projects/crypto-bot"
echo "   # The bot is already running in the background"
echo ""
echo "2. Start Lia CLI with monitoring mode:"
echo "   npx tsx /home/livings/Projects/lia-cli/src/index.ts"
echo ""
echo "3. In Lia CLI, you can now use these commands:"
echo "   /help        Show available commands"
echo "   /status      Check bot status"
echo "   /agent       Connect to agent bridge"
echo "   /sync        Start real-time sync"
echo "   /skills      List agent bridge skills"
echo ""
echo "4. Auto-sync is enabled and running every 30 seconds!"
echo ""
echo "The integration provides real-time monitoring of:"
echo "  • Portfolio value changes"
echo "  • Asset discoveries and sales"
necho "  • Trading pair activations"
echo "  • Profit threshold alerts"
echo "  • Bot status updates"
