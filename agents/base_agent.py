"""
Base agent class for the War Room system.
All specialized agents inherit from this class.
Uses Ollama (local LLM) via its REST API.
"""

import json
import os
import time
import urllib.request
import urllib.error
from abc import ABC, abstractmethod

from utils.logger import WarRoomLogger

OLLAMA_BASE_URL = "http://localhost:11434"
OLLAMA_MODEL = "llama3:latest"
MAX_RETRIES = 3
BASE_RETRY_DELAY = 5


class BaseAgent(ABC):
    """Abstract base class for all war room agents."""

    def __init__(self, name: str, role: str, logger: WarRoomLogger):
        self.name = name
        self.role = role
        self.logger = logger

    def call_llm(self, system_prompt: str, user_prompt: str) -> str:
        """Send a prompt to the local Ollama LLM with retry logic."""
        self.logger.log_llm_call(
            self.name,
            prompt_summary=f"System: {system_prompt[:100]}... | User: {user_prompt[:100]}...",
            response_summary="(awaiting response)",
        )

        payload = json.dumps({
            "model": OLLAMA_MODEL,
            "prompt": f"SYSTEM INSTRUCTIONS:\n{system_prompt}\n\nUSER INPUT:\n{user_prompt}",
            "stream": False,
        }).encode("utf-8")

        for attempt in range(1, MAX_RETRIES + 1):
            try:
                req = urllib.request.Request(
                    f"{OLLAMA_BASE_URL}/api/generate",
                    data=payload,
                    headers={"Content-Type": "application/json"},
                    method="POST",
                )
                with urllib.request.urlopen(req, timeout=120) as resp:
                    result = json.loads(resp.read().decode("utf-8"))
                    text = result.get("response", "")
                    self.logger.entries[-1]["response_summary"] = text[:500]
                    return text
            except Exception as e:
                if attempt < MAX_RETRIES:
                    delay = BASE_RETRY_DELAY * attempt
                    print(f"    ⏳ LLM error (attempt {attempt}/{MAX_RETRIES}). Retrying in {delay}s...")
                    time.sleep(delay)
                    continue
                error_msg = f"LLM call failed after {attempt} attempt(s): {str(e)}"
                self.logger.entries[-1]["response_summary"] = error_msg
                raise RuntimeError(error_msg) from e

    def call_tool(self, tool_func, tool_name: str, **kwargs) -> dict:
        """Invoke a tool function and log the call."""
        result = tool_func(**kwargs)
        result_str = json.dumps(result, default=str)
        self.logger.log_tool_call(
            self.name,
            tool_name=tool_name,
            args=kwargs if not any(isinstance(v, list) and len(v) > 5 for v in kwargs.values()) else {k: f"<{type(v).__name__} len={len(v)}>" if isinstance(v, list) else v for k, v in kwargs.items()},
            result_summary=result_str[:300],
        )
        return result

    @abstractmethod
    def run(self, context: dict) -> dict:
        """Execute the agent's analysis and return structured output."""
        pass
