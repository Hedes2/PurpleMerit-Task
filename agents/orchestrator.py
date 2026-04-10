"""
Orchestrator — coordinates all agents, manages workflow, and produces the final decision.
"""

import json
import time
import urllib.request

from agents.base_agent import OLLAMA_BASE_URL, OLLAMA_MODEL, MAX_RETRIES, BASE_RETRY_DELAY
from agents.data_analyst_agent import DataAnalystAgent
from agents.pm_agent import PMAgent
from agents.marketing_agent import MarketingAgent
from agents.risk_agent import RiskAgent
from utils.logger import WarRoomLogger


class Orchestrator:
    """
    War Room Orchestrator.
    Manages the multi-agent workflow:
      Phase 1: Data Analyst, PM, Marketing agents analyze independently
      Phase 2: Risk/Critic agent reviews all Phase 1 outputs
      Phase 3: Orchestrator synthesizes final decision via LLM
    """

    def __init__(self, logger: WarRoomLogger):
        self.logger = logger
        self.data_analyst = DataAnalystAgent(logger)
        self.pm = PMAgent(logger)
        self.marketing = MarketingAgent(logger)
        self.risk = RiskAgent(logger)

    def run(self, context: dict) -> dict:
        """Execute the full war room workflow and return the final decision."""

        self.logger.log_orchestrator_event(
            "WAR ROOM SESSION STARTED",
            "Initiating multi-agent analysis for PurpleMerit Smart Collections launch."
        )

        # ── Phase 1: Independent Analysis ─────────────────────────────────
        self.logger.log_orchestrator_event(
            "PHASE 1: INDEPENDENT ANALYSIS",
            "Running Data Analyst, Product Manager, and Marketing agents in sequence."
        )

        results = {}

        results["data_analyst"] = self.data_analyst.run(context)
        results["pm"] = self.pm.run(context)
        results["marketing"] = self.marketing.run(context)

        # ── Phase 2: Risk/Critic Review ───────────────────────────────────
        self.logger.log_orchestrator_event(
            "PHASE 2: RISK/CRITIC REVIEW",
            "Risk agent will review and challenge all Phase 1 analyses."
        )

        risk_context = {**context, "prior_analyses": results}
        results["risk"] = self.risk.run(risk_context)

        # ── Phase 3: Final Synthesis ──────────────────────────────────────
        self.logger.log_orchestrator_event(
            "PHASE 3: FINAL SYNTHESIS",
            "Synthesizing all agent outputs into final structured decision."
        )

        final_decision = self._synthesize(results, context.get("release_notes", ""))

        self.logger.log_orchestrator_event(
            "WAR ROOM SESSION COMPLETE",
            f"Final decision: {final_decision.get('decision', 'UNKNOWN')}"
        )

        return final_decision

    def _synthesize(self, results: dict, release_notes: str) -> dict:
        """Use LLM to synthesize all agent outputs into the final structured decision."""

        agent_analyses = {}
        for key, result in results.items():
            agent_analyses[key] = {
                "agent": result.get("agent", key),
                "analysis": result.get("analysis", "")[:1500],
            }

        analyses_json = json.dumps(agent_analyses, indent=2, default=str)

        system_prompt = """You are the War Room Coordinator for PurpleMerit's product launch.
You have received analyses from four agents: Data Analyst, Product Manager, Marketing/Comms, and Risk/Critic.
Your job is to synthesize all perspectives into a single, actionable decision.

You MUST output ONLY valid JSON (no markdown, no code fences) with EXACTLY this structure:
{
  "decision": "Proceed" or "Pause" or "Roll Back",
  "rationale": {
    "key_drivers": ["list of 3-5 key factors driving the decision"],
    "metric_references": {
      "metric_name": {"current": value, "trend": "description"}
    },
    "feedback_summary": "2-3 sentence summary of user feedback"
  },
  "risk_register": [
    {"risk": "description", "severity": "Critical/High/Medium/Low", "likelihood": "High/Medium/Low", "mitigation": "action"}
  ],
  "action_plan": {
    "next_24h": [{"action": "description", "owner": "role/team"}],
    "next_48h": [{"action": "description", "owner": "role/team"}]
  },
  "communication_plan": {
    "internal": "messaging guidance for internal teams",
    "external": "messaging guidance for users/public"
  },
  "confidence_score": 0.0 to 1.0,
  "confidence_improvement": ["list of things that would increase confidence"]
}

Be decisive. Weigh all perspectives but make a clear call. The action plan should be specific and actionable."""

        user_prompt = f"""Here are the analyses from all war room agents:

{analyses_json}

RELEASE NOTES:
{release_notes}

Synthesize these into a final launch decision. Output ONLY valid JSON."""

        self.logger.log_orchestrator_event("LLM SYNTHESIS", "Generating final structured decision")

        full_prompt = f"SYSTEM INSTRUCTIONS:\n{system_prompt}\n\nUSER INPUT:\n{user_prompt}"
        payload = json.dumps({
            "model": OLLAMA_MODEL,
            "prompt": full_prompt,
            "stream": False,
        }).encode("utf-8")

        # LLM call with retry logic
        raw_text = None
        for attempt in range(1, MAX_RETRIES + 1):
            try:
                req = urllib.request.Request(
                    f"{OLLAMA_BASE_URL}/api/generate",
                    data=payload,
                    headers={"Content-Type": "application/json"},
                    method="POST",
                )
                with urllib.request.urlopen(req, timeout=180) as resp:
                    result = json.loads(resp.read().decode("utf-8"))
                    raw_text = result.get("response", "")
                    break
            except Exception as e:
                if attempt < MAX_RETRIES:
                    delay = BASE_RETRY_DELAY * attempt
                    print(f"    ⏳ LLM error (attempt {attempt}/{MAX_RETRIES}). Retrying in {delay}s...")
                    time.sleep(delay)
                    continue
                raise RuntimeError(f"LLM synthesis failed after {attempt} attempt(s): {str(e)}") from e

        if raw_text is None:
            return {"decision": "Pause", "error": "Failed to get LLM response"}

        # Parse JSON from response
        try:
            if "```json" in raw_text:
                raw_text = raw_text.split("```json")[1].split("```")[0].strip()
            elif "```" in raw_text:
                raw_text = raw_text.split("```")[1].split("```")[0].strip()
            decision = json.loads(raw_text)
        except json.JSONDecodeError:
            start = raw_text.find("{")
            end = raw_text.rfind("}") + 1
            if start != -1 and end > start:
                try:
                    decision = json.loads(raw_text[start:end])
                except json.JSONDecodeError:
                    decision = {
                        "decision": "Pause",
                        "rationale": {"raw_response": raw_text},
                        "error": "Failed to parse LLM response as JSON",
                    }
            else:
                decision = {
                    "decision": "Pause",
                    "rationale": {"raw_response": raw_text},
                    "error": "Failed to parse LLM response as JSON",
                }

        return decision
