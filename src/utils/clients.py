"""Client factory functions for OpenAI SDK."""

import os
from openai import OpenAI
from src.config import OPENROUTER_BASE_URL


def create_client() -> OpenAI:
    """Create OpenAI client configured for OpenRouter (subject models)."""
    api_key = os.getenv("OPENROUTER_API_KEY")
    if not api_key:
        raise ValueError("OPENROUTER_API_KEY environment variable not set")

    return OpenAI(
        base_url=OPENROUTER_BASE_URL,
        api_key=api_key
    )
