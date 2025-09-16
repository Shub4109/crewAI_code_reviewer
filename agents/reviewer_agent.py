# agents/reviewer_agent.py

import os
from typing import Any, List, Optional

from dotenv import load_dotenv
load_dotenv()

# --- Gemini setup (same pattern as your sanity.py) ---
import google.generativeai as genai

api_key = os.getenv("GOOGLE_API_KEY")
if not api_key:
    raise ValueError("❌ GOOGLE_API_KEY not found in .env")

genai.configure(api_key=api_key)

_GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-1.5-flash")
_TEMPERATURE = float(os.getenv("GEMINI_TEMPERATURE", "0.3"))

gemini_model = genai.GenerativeModel(
    _GEMINI_MODEL,
    generation_config={"temperature": _TEMPERATURE},
)

# --- LangChain Runnable wrapper so CrewAI can compose pipelines ---
from pydantic.v1 import PrivateAttr  # IMPORTANT: use v1 shim
from langchain_core.runnables import RunnableSerializable
from langchain_core.messages import AIMessage, BaseMessage


def _coerce_prompt(input_data) -> str:
    """
    CrewAI/LangChain may pass:
      - str
      - dict (often {'input': '...'})
      - list[BaseMessage] (chat-style history)
    Normalize to a single prompt string.
    """
    if isinstance(input_data, dict):
        return input_data.get("input") or str(input_data)

    if isinstance(input_data, list) and input_data and isinstance(input_data[0], BaseMessage):
        parts = []
        for m in input_data:
            role = (
                "system" if getattr(m, "type", "") == "system"
                else "user" if getattr(m, "type", "") in ("human", "user")
                else "assistant"
            )
            parts.append(f"{role.upper()}: {m.content}")
        return "\n".join(parts)

    return str(input_data)


class GeminiWrapper(RunnableSerializable):
    """
    LangChain-compatible wrapper for Gemini.
    Uses PrivateAttr to store non-serializable state. Implements .invoke() and .bind().
    """
    _model: Any = PrivateAttr()
    _stop_sequences: Optional[List[str]] = PrivateAttr(default=None)

    def __init__(self, model: Any):
        super().__init__()
        self._model = model
        self._stop_sequences = None

    def invoke(self, input_data, config=None, **kwargs):
        prompt = _coerce_prompt(input_data)

        # Apply per-call generation config (stop sequences) if set via .bind()
        generation_config = {"stop_sequences": self._stop_sequences} if self._stop_sequences else None

        resp = self._model.generate_content(prompt, generation_config=generation_config)
        text = getattr(resp, "text", "") or ""
        return AIMessage(content=text)

    def bind(self, **kwargs):
        """
        CrewAI calls llm.bind(stop=[...]) (LangChain convention).
        Return a new wrapper instance carrying the same model, with updated stop seqs.
        """
        new_wrapper = GeminiWrapper(self._model)
        stop = kwargs.get("stop") or kwargs.get("stop_sequences")
        if stop:
            new_wrapper._stop_sequences = list(stop)
        return new_wrapper


# --- CrewAI agent factory ---
from crewai import Agent

def get_reviewer_agent():
    """
    Create a CrewAI Agent that uses Gemini via a LangChain-compatible Runnable.
    """
    return Agent(
        role="Code Reviewer",
        goal="Review Python, PySpark, and SQL code for bugs, performance issues, and best practices.",
        backstory=(
            "You are an expert software engineer reviewing code for a data engineering team. "
            "Be specific, actionable, and production-focused."
        ),
        llm=GeminiWrapper(gemini_model),
    )
