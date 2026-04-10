"""
PurpleMerit War Room — Multi-Agent Launch Decision System
Entry point: loads data, runs orchestration, outputs final decision + trace log.
"""

import json
import os
import sys

from dotenv import load_dotenv

from agents.orchestrator import Orchestrator
from utils.logger import WarRoomLogger


def load_data() -> dict:
    """Load all mock dashboard data from the data/ directory."""
    data_dir = os.path.join(os.path.dirname(__file__), "data")

    # Load metrics
    with open(os.path.join(data_dir, "metrics.json"), "r", encoding="utf-8") as f:
        metrics_raw = json.load(f)
    metrics = metrics_raw["metrics"]

    # Load user feedback
    with open(os.path.join(data_dir, "user_feedback.json"), "r", encoding="utf-8") as f:
        feedback_raw = json.load(f)
    feedback = feedback_raw["feedback"]

    # Load release notes
    with open(os.path.join(data_dir, "release_notes.md"), "r", encoding="utf-8") as f:
        release_notes = f.read()

    return {
        "metrics": metrics,
        "feedback": feedback,
        "release_notes": release_notes,
    }


def main():
    # Load environment variables
    load_dotenv()

    if not os.environ.get("GEMINI_API_KEY"):
        print("ERROR: GEMINI_API_KEY not set. Please create a .env file or set the environment variable.")
        sys.exit(1)

    # Output directory
    output_dir = os.path.join(os.path.dirname(__file__), "output")
    os.makedirs(output_dir, exist_ok=True)

    # Initialize logger
    logger = WarRoomLogger()

    print("\n" + "█" * 70)
    print("  PURPLEMERIT WAR ROOM — Smart Collections Launch Decision")
    print("  Multi-Agent Coordination System")
    print("█" * 70)

    # Load data
    print("\n📂 Loading dashboard data...")
    context = load_data()
    print(f"  ✓ Metrics: {len(context['metrics'])} days of data")
    print(f"  ✓ Feedback: {len(context['feedback'])} entries")
    print(f"  ✓ Release notes loaded")

    # Run orchestration
    print("\n🚀 Starting War Room session...\n")
    orchestrator = Orchestrator(logger)
    final_decision = orchestrator.run(context)

    # Save final decision
    decision_path = os.path.join(output_dir, "final_decision.json")
    with open(decision_path, "w", encoding="utf-8") as f:
        json.dump(final_decision, f, indent=2, default=str)
    print(f"\n📄 Final decision saved to {decision_path}")

    # Save trace log
    logger.save_trace(output_dir)

    # Print summary
    print("\n" + "█" * 70)
    print("  WAR ROOM DECISION SUMMARY")
    print("█" * 70)
    print(f"\n  🎯 Decision: {final_decision.get('decision', 'UNKNOWN')}")
    print(f"  📊 Confidence: {final_decision.get('confidence_score', 'N/A')}")

    if "rationale" in final_decision:
        drivers = final_decision["rationale"].get("key_drivers", [])
        if drivers:
            print("\n  Key Drivers:")
            for d in drivers[:5]:
                print(f"    • {d}")

    if "risk_register" in final_decision:
        risks = final_decision["risk_register"]
        if risks:
            print(f"\n  ⚠️  Top Risks ({len(risks)}):")
            for r in risks[:3]:
                print(f"    • [{r.get('severity', '?')}] {r.get('risk', '?')}")

    print("\n" + "█" * 70)
    print("  Full output: output/final_decision.json")
    print("  Trace log:   output/trace.log")
    print("█" * 70 + "\n")

    # Print trace summary
    trace_summary = logger.get_summary()
    print(f"📊 Trace Summary: {trace_summary['total_steps']} steps | "
          f"Agents: {', '.join(trace_summary['agents_involved'])} | "
          f"Tools: {', '.join(trace_summary['tools_used'])}")

    return final_decision


if __name__ == "__main__":
    main()
