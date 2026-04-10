"""
Structured trace logger for the War Room system.
Records every agent step, tool call, and LLM interaction with timestamps.
"""

import datetime
import json
import os


class WarRoomLogger:
    """Centralized logger that records all war room activity for traceability."""

    def __init__(self):
        self.entries: list[dict] = []
        self._step_counter = 0

    def _next_step(self) -> int:
        self._step_counter += 1
        return self._step_counter

    def _timestamp(self) -> str:
        return datetime.datetime.now().isoformat()

    def log_agent_start(self, agent_name: str, role: str):
        entry = {
            "step": self._next_step(),
            "timestamp": self._timestamp(),
            "type": "AGENT_START",
            "agent": agent_name,
            "role": role,
        }
        self.entries.append(entry)
        print(f"\n{'='*70}")
        print(f"[STEP {entry['step']}] 🚀 AGENT START: {agent_name}")
        print(f"  Role: {role}")
        print(f"  Time: {entry['timestamp']}")
        print(f"{'='*70}")

    def log_tool_call(self, agent_name: str, tool_name: str, args: dict, result_summary: str):
        entry = {
            "step": self._next_step(),
            "timestamp": self._timestamp(),
            "type": "TOOL_CALL",
            "agent": agent_name,
            "tool": tool_name,
            "arguments": args,
            "result_summary": result_summary,
        }
        self.entries.append(entry)
        print(f"\n  [STEP {entry['step']}] 🔧 TOOL CALL by {agent_name}")
        print(f"    Tool: {tool_name}")
        print(f"    Args: {json.dumps(args, default=str)}")
        print(f"    Result: {result_summary[:200]}")

    def log_llm_call(self, agent_name: str, prompt_summary: str, response_summary: str):
        entry = {
            "step": self._next_step(),
            "timestamp": self._timestamp(),
            "type": "LLM_CALL",
            "agent": agent_name,
            "prompt_summary": prompt_summary[:300],
            "response_summary": response_summary[:500],
        }
        self.entries.append(entry)
        print(f"\n  [STEP {entry['step']}] 🤖 LLM CALL by {agent_name}")
        print(f"    Prompt: {prompt_summary[:150]}...")
        print(f"    Response: {response_summary[:200]}...")

    def log_agent_complete(self, agent_name: str, output_summary: str):
        entry = {
            "step": self._next_step(),
            "timestamp": self._timestamp(),
            "type": "AGENT_COMPLETE",
            "agent": agent_name,
            "output_summary": output_summary[:500],
        }
        self.entries.append(entry)
        print(f"\n  [STEP {entry['step']}] ✅ AGENT COMPLETE: {agent_name}")
        print(f"    Output: {output_summary[:200]}...")
        print(f"{'='*70}")

    def log_orchestrator_event(self, event: str, details: str = ""):
        entry = {
            "step": self._next_step(),
            "timestamp": self._timestamp(),
            "type": "ORCHESTRATOR",
            "event": event,
            "details": details[:300],
        }
        self.entries.append(entry)
        print(f"\n{'*'*70}")
        print(f"[STEP {entry['step']}] 🎯 ORCHESTRATOR: {event}")
        if details:
            print(f"  {details[:200]}")
        print(f"{'*'*70}")

    def save_trace(self, output_dir: str):
        os.makedirs(output_dir, exist_ok=True)
        filepath = os.path.join(output_dir, "trace.log")
        with open(filepath, "w", encoding="utf-8") as f:
            for entry in self.entries:
                f.write(json.dumps(entry, indent=2, default=str) + "\n---\n")
        print(f"\n📝 Trace log saved to {filepath} ({len(self.entries)} entries)")
        return filepath

    def get_summary(self) -> dict:
        types = {}
        agents = set()
        tools = set()
        for e in self.entries:
            types[e["type"]] = types.get(e["type"], 0) + 1
            if "agent" in e:
                agents.add(e["agent"])
            if "tool" in e:
                tools.add(e["tool"])
        return {
            "total_steps": self._step_counter,
            "entry_types": types,
            "agents_involved": list(agents),
            "tools_used": list(tools),
        }
