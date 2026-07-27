"""
agent/llm_client.py

LLM client for the two call sites that need one (scoring, fix generation /
orchestration). Uses any OpenAI-compatible tool-calling endpoint; defaults
to Groq's hosted open-weight models. Override LLM_BASE_URL/LLM_API_KEY/
LLM_*_MODEL to point at a different OpenAI-compatible provider (Together,
Fireworks, a local vLLM or Ollama server, ...) instead.

No key set -> callers fall back to their own offline path (heuristic
scoring; fix generation has none and raises).

All chat-completion calls should go through create_chat_completion() below
rather than calling client().chat.completions.create() directly -- it adds
a small client-side delay between requests (LLM_MIN_INTERVAL_SECONDS) to
avoid tripping per-minute rate limits, and raises the typed
RateLimitExhausted on a 429 so callers can stop cleanly instead of
retrying into a wall (a daily token-quota 429 won't clear on retry).
"""
from __future__ import annotations

import os
import time
from typing import Dict, List, Optional

BASE_URL = os.environ.get("LLM_BASE_URL", "https://api.groq.com/openai/v1")
# Scoring uses the 70B model rather than 8b-instant: on Groq's free tier it has a
# larger per-minute token budget, so a scoring batch no longer trips the "request
# too large for the TPM limit" 413 that forced the whole pass onto the heuristic.
# Override with LLM_SCORING_MODEL to point at any other model/provider.
SCORING_MODEL = os.environ.get("LLM_SCORING_MODEL", "llama-3.3-70b-versatile")
FIX_MODEL = os.environ.get("LLM_FIX_MODEL", "llama-3.1-8b-instant")
ORCH_MODEL = os.environ.get("LLM_ORCH_MODEL", "llama-3.1-8b-instant")

MIN_INTERVAL_SECONDS = float(os.environ.get("LLM_MIN_INTERVAL_SECONDS", "1.0"))

_last_call_ts = 0.0


class RateLimitExhausted(RuntimeError):
    """The provider returned 429. Callers should stop and surface this
    cleanly rather than retrying/self-correcting -- retrying a 429
    immediately just burns another request against the same limit."""


def api_key() -> Optional[str]:
    return os.environ.get("LLM_API_KEY") or os.environ.get("GROQ_API_KEY")


def have_key() -> bool:
    return bool(api_key())


def client():
    import openai
    return openai.OpenAI(api_key=api_key(), base_url=BASE_URL)


def create_chat_completion(**kwargs):
    """client().chat.completions.create(**kwargs), but paced to avoid
    tripping per-minute rate limits, and with 429s converted to
    RateLimitExhausted instead of a raw provider exception."""
    global _last_call_ts
    import openai

    elapsed = time.monotonic() - _last_call_ts
    if elapsed < MIN_INTERVAL_SECONDS:
        time.sleep(MIN_INTERVAL_SECONDS - elapsed)

    try:
        return client().chat.completions.create(**kwargs)
    except openai.RateLimitError as e:
        raise RateLimitExhausted(str(e)) from e
    finally:
        _last_call_ts = time.monotonic()


def to_openai_tools(anthropic_tool_schemas: List[Dict]) -> List[Dict]:
    """mcp_server/tools.py's TOOL_SCHEMAS are Anthropic-style
    {name, description, input_schema}; convert to OpenAI-style
    {"type": "function", "function": {name, description, parameters}}."""
    return [
        {
            "type": "function",
            "function": {
                "name": t["name"],
                "description": t["description"],
                "parameters": t["input_schema"],
            },
        }
        for t in anthropic_tool_schemas
    ]
