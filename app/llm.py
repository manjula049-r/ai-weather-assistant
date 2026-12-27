"""
llm.py - Talks to the AI language model (LLM).

The LLM's ONLY job here is to understand the user's question and decide:
  1. Which city are they asking about?
  2. Do they want today's weather, the 7-day forecast, or a specific day?

The LLM NEVER generates weather data itself. It returns a small JSON
"plan", and our code fetches the real data from Open-Meteo.

You need an LLM API key for this to work. It is read from an environment
variable so the key is never written into the code.
"""

import json
import os
from pathlib import Path

import httpx

# --- Load settings from the .env file (next to requirements.txt) ---
_ENV_FILE = Path(__file__).parent.parent / ".env"


def _load_env_file() -> None:
    """Read simple KEY=value lines from .env and set them as environment
    variables, unless they are already set (real env vars win)."""
    if not _ENV_FILE.exists():
        return
    for line in _ENV_FILE.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, _, value = line.partition("=")
        os.environ.setdefault(key.strip(), value.strip())


_load_env_file()

# Read settings from environment variables (with friendly defaults).
API_KEY = os.environ.get("LLM_API_KEY", "")
BASE_URL = os.environ.get("LLM_BASE_URL", "https://api.openai.com/v1")
MODEL = os.environ.get("LLM_MODEL", "gpt-4o-mini")

SYSTEM_PROMPT = """You interpret weather questions. Reply ONLY with JSON, no other text.
Given a user question, extract:
- "city": the city name mentioned (string), or null if none.
- "intent": one of "today", "week", or "question".

Examples:
"Will it rain tomorrow in Boston?" -> {"city": "Boston", "intent": "question"}
"What's the weather in Tokyo?" -> {"city": "Tokyo", "intent": "today"}
"7 day forecast for Paris" -> {"city": "Paris", "intent": "week"}
"hello" -> {"city": null, "intent": "question"}
"""


async def parse_question(question: str) -> dict:
    """Ask the LLM to turn a natural-language question into a small JSON plan."""
    if not API_KEY:
        # No key configured yet: use a simple word-based fallback so the
        # app still works. We strip common words and treat what's left
        # as the city name.
        return {"city": naive_city_guess(question), "intent": "question"}

    try:
        async with httpx.AsyncClient(timeout=30) as client:
            resp = await client.post(
                f"{BASE_URL}/chat/completions",
                headers={
                    "Authorization": f"Bearer {API_KEY}",
                    "HTTP-Referer": "http://127.0.0.1:8000",
                    "X-Title": "AI Weather Assistant",
                },
                json={
                    "model": MODEL,
                    "messages": [
                        {"role": "system", "content": SYSTEM_PROMPT},
                        {"role": "user", "content": question},
                    ],
                    "temperature": 0,
                },
            )
            resp.raise_for_status()
            text = resp.json()["choices"][0]["message"]["content"]
    except httpx.HTTPStatusError:
        # Rate limited, model unavailable, etc. Fall back to the simple
        # word-based guess so the app keeps working.
        return {"city": naive_city_guess(question), "intent": "question"}

    try:
        # The model may wrap JSON in ```json ... ``` - strip that if present.
        text = text.strip().removeprefix("```json").removeprefix("```")
        text = text.removesuffix("```").strip()
        return json.loads(text)
    except json.JSONDecodeError:
        return {"city": None, "intent": "question"}


# Words we ignore when guessing the city without an LLM.
STOP_WORDS = {
    "will", "it", "rain", "tomorrow", "today", "weather", "the", "in", "at",
    "is", "what", "whats", "how", "a", "for", "forecast", "week", "7",
    "day", "days", "like", "there", "hot", "cold", "sunny", "snow", "snowing",
    "raining", "going", "to", "be", "do", "i", "need", "an", "umbrella",
    "temperature", "humidity", "wind", "show", "me", "hi", "hello", "hey",
    "next", "this", "on", "of", "give", "tell", "get", "check", "please",
    "now", "current", "currently", "about", "much", "chance", "going",
}


def naive_city_guess(question: str) -> str | None:
    """Very simple fallback: remove common words, try what remains as a city."""
    words = [
        w.strip("?!.,'\"")
        for w in question.split()
        if w.strip("?!.,'\"").lower() not in STOP_WORDS
    ]
    return " ".join(words) if words else None
