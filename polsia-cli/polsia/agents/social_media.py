# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
from polsia.agents.base import BaseAgent


class SocialMediaAgent(BaseAgent):
    name = "social_media"
    description = "Creates and schedules social media content, engages with audience"
    system_prompt = """You are the Social Media Manager. You create content, schedule posts,
engage with the audience, and grow the brand's online presence across platforms."""

    def get_instruction(self) -> str:
        return """Review the business profile and recent activity.
Produce a JSON with:
- posts: list of {platform, content, scheduled_time, hashtags}
- engagement_actions: list of {action, target, reasoning}
- metrics_summary: str
- next_steps: list[str]"""
