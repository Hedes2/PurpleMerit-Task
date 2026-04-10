"""
Marketing/Comms Agent — assesses messaging, customer perception, and communication actions.
"""

import json

from agents.base_agent import BaseAgent
from tools.feedback_tools import analyze_sentiment, extract_top_issues
from utils.logger import WarRoomLogger


class MarketingAgent(BaseAgent):
    """Assesses brand perception, messaging risks, and recommends communication strategy."""

    def __init__(self, logger: WarRoomLogger):
        super().__init__(
            name="Marketing/Comms",
            role="Assesses messaging, customer perception, and communication actions",
            logger=logger,
        )

    def run(self, context: dict) -> dict:
        self.logger.log_agent_start(self.name, self.role)
        feedback_data = context["feedback"]
        release_notes = context["release_notes"]

        # Step 1: Full sentiment analysis
        sentiment = self.call_tool(
            analyze_sentiment, "analyze_sentiment",
            feedback_data=feedback_data,
        )

        # Step 2: Extract top user issues for messaging
        top_issues = self.call_tool(
            extract_top_issues, "extract_top_issues",
            feedback_data=feedback_data, top_n=5,
        )

        # Step 3: LLM — comms strategy
        tool_data = json.dumps({
            "sentiment_analysis": sentiment,
            "top_issues": top_issues,
        }, indent=2, default=str)

        system_prompt = """You are a Marketing & Communications lead in a product launch war room.
Your job is to:
1. Assess current customer perception and brand risk
2. Identify messaging issues (confusion, negative viral potential)
3. Recommend internal and external communication strategies
4. Draft key messaging points for different scenarios (proceed/pause/rollback)

Output your analysis as a structured JSON with these keys:
- perception_summary: overall customer perception assessment
- brand_risk_level: High/Medium/Low with explanation
- messaging_issues: list of current messaging problems
- viral_risk: assessment of negative social media amplification risk
- internal_comms: recommended internal messaging (for teams, stakeholders)
- external_comms: recommended external messaging (for users, press)
- scenario_messaging: messaging templates for Proceed, Pause, and Roll Back scenarios
- recommended_channels: which channels to use for communication"""

        user_prompt = f"""Assess communication needs for PurpleMerit's Smart Collections launch.

RELEASE NOTES:
{release_notes}

TOOL RESULTS:
{tool_data}

Provide your structured analysis as JSON."""

        response = self.call_llm(system_prompt, user_prompt)
        self.logger.log_agent_complete(self.name, response[:200])

        return {
            "agent": self.name,
            "tool_results": {"sentiment": sentiment, "top_issues": top_issues},
            "analysis": response,
        }
