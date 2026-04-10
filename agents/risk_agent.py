"""
Risk/Critic Agent — challenges assumptions, highlights risks, and requests additional evidence.
"""

import json

from agents.base_agent import BaseAgent
from tools.metric_tools import detect_anomalies
from utils.logger import WarRoomLogger


class RiskAgent(BaseAgent):
    """Challenges other agents' analyses, highlights under-examined risks, identifies evidence gaps."""

    def __init__(self, logger: WarRoomLogger):
        super().__init__(
            name="Risk/Critic",
            role="Challenges assumptions, highlights risks, and requests additional evidence",
            logger=logger,
        )

    def run(self, context: dict) -> dict:
        self.logger.log_agent_start(self.name, self.role)
        metrics_data = context["metrics"]
        prior_analyses = context.get("prior_analyses", {})

        # Step 1: Independent anomaly verification on all critical metrics
        all_metrics = [
            "crash_rate", "api_latency_p95_ms", "payment_success_rate",
            "d1_retention", "d7_retention", "support_tickets",
        ]
        independent_anomalies = {}
        for name in all_metrics:
            independent_anomalies[name] = self.call_tool(
                detect_anomalies, "detect_anomalies",
                metrics_data=metrics_data, metric_name=name, threshold_std=1.5,
            )

        # Step 2: LLM — challenge and critique
        tool_data = json.dumps(independent_anomalies, indent=2, default=str)
        prior_data = json.dumps(
            {k: v.get("analysis", "")[:800] for k, v in prior_analyses.items()},
            indent=2, default=str,
        )

        system_prompt = """You are a senior Risk Analyst / Devil's Advocate in a product launch war room.
Your job is to:
1. Challenge the analyses provided by other agents (PM, Data Analyst, Marketing)
2. Highlight risks that may have been under-examined or downplayed
3. Identify gaps in evidence and what additional data is needed
4. Provide an independent risk assessment using a lower anomaly threshold (1.5σ)
5. Stress-test the decision: what could go wrong if we proceed? If we roll back?

Be constructively critical. Don't just disagree — provide evidence-based counterpoints.
Output your analysis as a structured JSON with these keys:
- challenges: list of specific challenges to other agents' conclusions (with agent name referenced)
- independent_findings: key findings from your own anomaly analysis
- risk_register: list of risks with severity (Critical/High/Medium/Low), likelihood, and impact
- evidence_gaps: list of missing data or analyses that should inform the decision
- worst_case_scenarios: what happens if we proceed and things get worse
- rollback_risks: risks associated with rolling back
- recommendation: your independent recommendation with confidence level"""

        user_prompt = f"""Review and challenge these analyses from the war room.

PRIOR AGENT ANALYSES:
{prior_data}

MY INDEPENDENT ANOMALY DETECTION (using stricter 1.5σ threshold):
{tool_data}

Provide your structured risk analysis as JSON."""

        response = self.call_llm(system_prompt, user_prompt)
        self.logger.log_agent_complete(self.name, response[:200])

        return {
            "agent": self.name,
            "tool_results": {"independent_anomalies": independent_anomalies},
            "analysis": response,
        }
