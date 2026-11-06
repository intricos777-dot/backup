// Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
// Agent Bridge Integration for Crypto-Bot and Lia

import fetch from 'node-fetch';
import { logger } from '../config/default.js';

// Configuration
const LIA_API_PORT = 4123;
const AGENT_LOG_DIR = "/tmp/coinbase-agent-bridge.log";

export class AgentBridge {
  private botStatusInterval: NodeJS.Timeout | null = null;
  private liaWebhookUrl: string = "http://localhost:4123/agent-message";

  async init(): Promise<void> {
    logger.info("Initializing Agent Bridge between Crypto-Bot and Lia");
    
    // Start status monitoring
    this.startStatusSync();
    
    // Register bridge endpoints
    logger.info("Agent Bridge endpoints available:", {
      status: `GET http://localhost:${LIA_API_PORT}/status`,
      skillCreation: `POST http://localhost:${LIA_API_PORT}/skill`,
      agentMessages: `POST http://localhost:${LIA_API_PORT}/agent-message`
    });
  }

  private startStatusSync(): void {
    // Sync status every 30 seconds for real-time updates
    this.botStatusInterval = setInterval(async () => {
      try {
        await this.syncBotStatus();
      } catch (err) {
        logger.error(`Status sync failed: ${err.message}`);
      }
    }, 30000);
    
    // Initial sync
    this.syncBotStatus();
    logger.info("Started real-time crypto-bot status sync to Lia");
  }

  private async syncBotStatus(): Promise<void> {
    const startTime = Date.now();
    
    try {
      const response = await fetch(`http://localhost:${LIA_API_PORT}/status`, {
        timeout: 5000,
        headers: { 'User-Agent': 'crypto-bot-agent-bridge' }
      });
      
      if (!response.ok) {
        throw new Error(`API responded with ${response.status}`);
      }
      
      const status = await response.json();
      const processingTime = Date.now() - startTime;
      
      // Extract key trading data
      const tradingData = {
        symbol: "PORTFOLIO",
        opportunity_type: "status_update",
        opportunity_data: {
          status: status.status,
          totalUsdValue: status.totalUsdValue,
          availableCount: status.available?.length || 0,
          stakedCount: status.staked?.length || 0,
          exchange: status.exchange,
          coinbaseConfigured: status.coinbaseConfigured,
          timestamp: status.timestamp,
          processingMs: processingTime
        },
        metadata: {
          source: "crypto-bot-sync",
          bridge: "lia-integration"
        }
      };
      
      // Forward to Lia's agent interface
      const agentResponse = await this.sendToLia(tradingData);
      
      if (agentResponse.success) {
        logger.info(`✅ Agent sync successful: $${status.totalUsdValue.toFixed(2)}, ${status.available?.length || 0} assets`);
        this.logAgentSync(``sync successful``, tradingData);
      } else {
        logger.error(`❌ Agent sync failed: ${agentResponse.error}`);
        this.logAgentSync(`sync failed`, tradingAgentData, agentResponse);
      }
      
    } catch (error) {
      logger.error(`❌ Status sync failed: ${error.message}`);
      this.logAgentSync(`sync error`, { error: error.message }, { success: false });
    }
  }

  private async sendToLia(data: any): Promise<any> {
    try {
      const response = await fetch(this.liaWebhookUrl, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          role: "system",
          content: this.formatTradingUpdate(data),
          source: "crypto-bot-bridge"
        }),
        timeout: 3000
      });
      
      return { 
        success: response.ok, 
        error: response.ok ? null : `HTTP ${response.status}` 
      };
      
    } catch (error) {
      return { success: false, error: error.message };
    }
  }

  private formatTradingUpdate(data: any): string {
    const { status, opportunity_data } = data;
    
    let message = `📊 **${status.status === 'running' ? 'Crypto Bot Active' : 'Crypto Bot Issue'}**\n\n`;
    message += `💰 **Portfolio Value:** $${opportunity_data.totalUsdValue.toFixed(2)}`;
    message += `\n📈 **Available Assets:** ${opportunity_data.availableCount}`;
    message += `\n🔒 **Staked Assets:** ${opportunity_data.stakedCount}`;
    message += `\n🏢 **Exchange:** ${opportunity_data.exchange}`;
    message += `\n✅ **Coinbase:** ${opportunity_data.coinbaseConfigured ? 'Configured' : 'Not Configured'}`;
    message += `\n⏱️ **Last Update:** ${opportunity_data.timestamp}`;
    
    if (opportunity_data.processingMs > 3000) {
      message += `\n⚠️ **Warning:** Slow processing (${opportunity_data.processingMs}ms)`;
    }
    
    return message;
  }

  private logAgentSync(level: string, data: any, extra: any = null): void {
    const timestamp = new Date().toISOString();
    const logEntry = {
      timestamp,
      level,
      source: "agent-bridge",
      data,
      extra,
      bridgeId: "crypto-bot-lia-v1"
    };
    
    console.log(`[${timestamp}] [${level}] Agent Bridge Event:`);
    console.log(logEntry);
  }

  // Trigger ability to create skills for specific trading events
  async triggerSkillCreation(event: any): Promise<void> {
    try {
      const skillData = {
        name: `crypto-${event.symbol?.toLowerCase() || 'portfolio'}-${Date.now().toString().slice(-6)}`,
        description: this.generateSkillDescription(event),
        content: this.generateSkillContent(event),
        source: "agent-bridge"
      };
      
      const response = await fetch(`http://localhost:${LIA_API_PORT}/skill`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(skillData)
      });
      
      if (response.ok) {
        logger.info(`✅ Skill created: ${skillData.name} for event: ${event.symbol}`);
      } else {
        logger.error(`❌ Skill creation failed: ${response.status}`);
      }
      
    } catch (error) {
      logger.error(`❌ Skill trigger error: ${error.message}`);
    }
  }

  private generateSkillDescription(event: any): string {
    return `Auto-generated skill for ${event.symbol || 'portfolio'} ${event.action || 'monitor'} event from crypto-bot at ${new Date().toISOString()}`;
  }

  private generateSkillContent(event: any): string {
    return `### ${event.symbol || 'Portfolio'} Trading Event\n\n` +
           `**Timestamp:** ${new Date().toISOString()}\n` +
           `**Description:** ${event.description || 'Trading event detected'}\n` +
           `**Value:** $${(event.value || 0).toFixed(2)}\n` +
           `\nThis skill was auto-created by the crypto-bot agent bridge to monitor and respond to trading opportunities in real-time.`;
  }

  public destroy(): void {
    if (this.botStatusInterval) {
      clearInterval(this.botStatusInterval);
      this.botStatusInterval = null;
    }
    logger.info("Agent Bridge shut down cleanly");
  }
}

export default AgentBridge;
