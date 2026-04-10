"""
PurpleMerit War Room — Web Dashboard
Flask app that runs the multi-agent system and displays results in a web UI.
"""

import json
import os
import threading
import time

from flask import Flask, render_template, jsonify, request
from dotenv import load_dotenv

from agents.orchestrator import Orchestrator
from utils.logger import WarRoomLogger

load_dotenv()

app = Flask(__name__)

# Global state for the run
run_state = {
    "status": "idle",       # idle | running | complete | error
    "progress": [],         # list of progress messages
    "result": None,         # final decision dict
    "trace": [],            # trace log entries
    "error": None,
}


def load_data() -> dict:
    data_dir = os.path.join(os.path.dirname(__file__), "data")
    with open(os.path.join(data_dir, "metrics.json"), "r", encoding="utf-8") as f:
        metrics = json.load(f)["metrics"]
    with open(os.path.join(data_dir, "user_feedback.json"), "r", encoding="utf-8") as f:
        feedback = json.load(f)["feedback"]
    with open(os.path.join(data_dir, "release_notes.md"), "r", encoding="utf-8") as f:
        release_notes = f.read()
    return {"metrics": metrics, "feedback": feedback, "release_notes": release_notes}


def run_war_room():
    """Run the war room in a background thread."""
    global run_state
    run_state["status"] = "running"
    run_state["progress"] = ["🚀 War Room session started..."]
    run_state["result"] = None
    run_state["trace"] = []
    run_state["error"] = None

    try:
        context = load_data()
        logger = WarRoomLogger()
        orchestrator = Orchestrator(logger)

        run_state["progress"].append("📊 Running Data Analyst Agent...")
        result = orchestrator.run(context)

        # Save outputs
        output_dir = os.path.join(os.path.dirname(__file__), "output")
        os.makedirs(output_dir, exist_ok=True)
        with open(os.path.join(output_dir, "final_decision.json"), "w", encoding="utf-8") as f:
            json.dump(result, f, indent=2, default=str)
        logger.save_trace(output_dir)

        run_state["result"] = result
        run_state["trace"] = logger.entries
        run_state["status"] = "complete"
        run_state["progress"].append("✅ War Room session complete!")

    except Exception as e:
        run_state["status"] = "error"
        run_state["error"] = str(e)
        run_state["progress"].append(f"❌ Error: {str(e)}")


@app.route("/")
def index():
    data = load_data()

    # Load previous result if exists
    result_path = os.path.join(os.path.dirname(__file__), "output", "final_decision.json")
    previous_result = None
    if os.path.exists(result_path):
        with open(result_path, "r", encoding="utf-8") as f:
            previous_result = json.load(f)

    # Load previous trace if exists
    trace_path = os.path.join(os.path.dirname(__file__), "output", "trace.log")
    trace_entries = []
    if os.path.exists(trace_path):
        with open(trace_path, "r", encoding="utf-8") as f:
            content = f.read()
            for block in content.split("---"):
                block = block.strip()
                if block:
                    try:
                        trace_entries.append(json.loads(block))
                    except json.JSONDecodeError:
                        pass

    return render_template("index.html",
                           metrics=data["metrics"],
                           feedback=data["feedback"],
                           result=previous_result,
                           trace=trace_entries,
                           run_status=run_state["status"])


@app.route("/run", methods=["POST"])
def run_analysis():
    if run_state["status"] == "running":
        return jsonify({"error": "Already running"}), 400
    thread = threading.Thread(target=run_war_room, daemon=True)
    thread.start()
    return jsonify({"status": "started"})


@app.route("/status")
def status():
    return jsonify({
        "status": run_state["status"],
        "progress": run_state["progress"],
        "error": run_state["error"],
    })


@app.route("/result")
def get_result():
    if run_state["result"]:
        return jsonify(run_state["result"])
    result_path = os.path.join(os.path.dirname(__file__), "output", "final_decision.json")
    if os.path.exists(result_path):
        with open(result_path, "r", encoding="utf-8") as f:
            return jsonify(json.load(f))
    return jsonify({"error": "No result yet"}), 404


if __name__ == "__main__":
    app.run(debug=True, port=5000)
