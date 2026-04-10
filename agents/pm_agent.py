"""
Product Manager Agent — defines success criteria, user impact, and go/no-go framing.
"""

import json

from agents.base_agent import BaseAgent
from tools.metric_tools import aggregate_metrics
from tools.feedback_tools import analyze_sentiment
from utils.logger import WarRoomLogger


class PMAgent(BaseAgent):
    """Evaluates launch against success criteria and frames the go/no-go decision."""

    def __init__(self, logger: WarRoomLogger):
        super().__init__(
            name="Product Manager",
            role="Defines success criteria, evaluates user impact, and frames go/no-go decision",
            logger=logger,
        )

    def run(self, context: dict) -> dict:
        self.logger.log_agent_start(self.name, self.role)
        metrics_data = context["metrics"]
        feedback_data = context["feedback"]
        release_notes = context["release_notes"]

        # Step 1: Check business-critical metrics
        business_metrics = ["signup_conversion", "dau", "d1_retention", "d7_retention", "payment_success_rate"]
        metric_summaries = {}
        for name in business_metrics:
            metric_summaries[name] = self.call_tool(
                aggregate_metrics, "aggregate_metrics",
                metrics_data=metrics_data, metric_name=name,
            )

        # Step 2: Sentiment overview for user impact
        sentiment = self.call_tool(
            analyze_sentiment, "analyze_sentiment",
            feedback_data=feedback_data,
        )

        # Step 3: LLM — evaluate against success criteria
        tool_data = json.dumps({
            "metric_summaries": metric_summaries,
            "sentiment_analysis": sentiment,
        }, indent=2, default=str)

        system_prompt = """You are a senior Product Manager in a product launch war room.
Your job is to:
1. Define clear success criteria for this launch
2. Evaluate the current state against those criteria
3. Assess user impact (both positive adoption and negative friction)
4. Frame the go/no-go decision with clear reasoning

Consider the release notes and known issues when forming your assessment.
Output your analysis as a structured JSON with these keys:
- success_criteria: list of criteria with target, actual, and pass/fail status
- user_impact_assessment: summary of how users are affected
- adoption_signals: positive indicators of feature adoption
- friction_points: negative indicators and user pain points
- go_nogo_recommendation: Proceed / Pause / Roll Back with reasoning
- conditions_for_proceed: what must be true to proceed
- priority_actions: list of immediate actions needed"""

        user_prompt = f"""Evaluate this product launch for PurpleMerit's Smart Collections feature.

RELEASE NOTES:
{release_notes}

TOOL RESULTS:
{tool_data}

Provide your structured analysis as JSON."""

        response = self.call_llm(system_prompt, user_prompt)
        self.logger.log_agent_complete(self.name, response[:200])

        return {
            "agent": self.name,
            "tool_results": {"metric_summaries": metric_summaries, "sentiment": sentiment},
            "analysis": response,
        }
