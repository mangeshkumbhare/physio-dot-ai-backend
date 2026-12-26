"""Shared OpenRouter chat client."""

from __future__ import annotations

from functools import lru_cache

from openai import OpenAI

from config.settings import settings


@lru_cache(maxsize=1)
def get_llm_client() -> OpenAI:
    """Create the chat client on first use so health checks need no API key."""
    if not settings.openrouter_api_key.strip():
        raise RuntimeError("OPENROUTER_API_KEY is missing; add it to the project .env file.")

    return OpenAI(
        api_key=settings.openrouter_api_key.strip(),
        base_url=settings.openrouter_base_url,
    )
