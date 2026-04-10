"""
Data Analyst Agent — analyses quantitative metrics, trends, anomalies, and confidence.
"""

import json

from agents.base_agent import BaseAgent
from tools.metric_tools import aggregate_metrics, detect_anomalies, compare_trends
from utils.logger import WarRoomLogger


class DataAnalystAgent(BaseAgent):
    """Analyzes all quantitative metrics, identifies anomalies and trends."""

    def __init__(self, logger: WarRoomLogger):
        super().__init__(
            name="Data Analyst",
            role="Analyses quantitative metrics, trends, anomalies, and statistical confidence",
            logger=logger,
        )

    def run(self, context: dict) -> dict:
        self.logger.log_agent_start(self.name, self.role)
        metrics_data = context["metrics"]

        # Step 1: Aggregate all 8 metrics
        metric_names = [
            "signup_conversion", "dau", "d1_retention", "d7_retention",
            "crash_rate", "api_latency_p95_ms", "payment_success_rate", "support_tickets",
        ]
        aggregations = {}
        for name in metric_names:
            aggregations[name] = self.call_tool(
                aggregate_metrics, "aggregate_metrics",
                metrics_data=metrics_data, metric_name=name,
            )

        # Step 2: Detect anomalies on critical metrics
        critical_metrics = ["crash_rate", "api_latency_p95_ms", "payment_success_rate", "support_tickets"]
        anomalies = {}
        for name in critical_metrics:
            anomalies[name] = self.call_tool(
                detect_anomalies, "detect_anomalies",
                metrics_data=metrics_data, metric_name=name,
            )

        # Step 3: Compare trends on key metrics
        trend_metrics = ["d1_retention", "d7_retention", "dau", "crash_rate", "api_latency_p95_ms"]
        trends = {}
        for name in trend_metrics:
            trends[name] = self.call_tool(
                compare_trends, "compare_trends",
                metrics_data=metrics_data, metric_name=name,
            )

        # Step 4: LLM synthesis
        tool_results = json.dumps({
            "aggregations": aggregations,
            "anomalies": anomalies,
            "trends": trends,
        }, indent=2, default=str)

        system_prompt = """You are a senior Data Analyst in a product launch war room.
Your job is to provide a clear, concise quantitative assessment of the launch metrics.
Focus on: key metric movements, statistical anomalies, trend directions, and data confidence.
Be specific with numbers. Flag anything that is concerning or unusually positive.
Provide your confidence level in the data (High/Medium/Low) and explain why.
Output your analysis as a structured JSON with these keys:
- summary: 2-3 sentence overview
- key_metrics_status: object with each metric's status (healthy/warning/critical) and brief note
- anomalies_flagged: list of significant anomalies with dates and severity
- trend_assessment: overall trend direction and key observations
- confidence_level: High/Medium/Low with reasoning
- concerns: list of top data-driven concerns
- positive_signals: list of positive indicators"""

        user_prompt = f"""Analyze these metrics from a 14-day product launch window.

TOOL RESULTS:
{tool_results}

Provide your structured analysis as JSON."""

        response = self.call_llm(system_prompt, user_prompt)
        self.logger.log_agent_complete(self.name, response[:200])

        return {
            "agent": self.name,
            "tool_results": {"aggregations": aggregations, "anomalies": anomalies, "trends": trends},
            "analysis": response,
        }
