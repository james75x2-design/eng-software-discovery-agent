"""LLM factory — returns a chat model for the configured provider."""
from __future__ import annotations

from app import config


def get_llm(temperature: float = 0.2):
    provider = config.LLM_PROVIDER

    if provider == "groq":
        from langchain_groq import ChatGroq

        if not config.GROQ_API_KEY:
            raise RuntimeError("GROQ_API_KEY not set. Copy .env.example to .env.")
        return ChatGroq(
            model=config.LLM_MODEL,
            temperature=temperature,
            api_key=config.GROQ_API_KEY,
        )

    if provider == "gemini":
        from langchain_google_genai import ChatGoogleGenerativeAI

        if not config.GOOGLE_API_KEY:
            raise RuntimeError("GOOGLE_API_KEY not set. Copy .env.example to .env.")
        return ChatGoogleGenerativeAI(
            model=config.LLM_MODEL,
            temperature=temperature,
            google_api_key=config.GOOGLE_API_KEY,
        )

    raise ValueError(f"Unknown LLM_PROVIDER: {provider!r} (use 'groq' or 'gemini')")
