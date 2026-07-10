"""OpenAI embedding service."""

import httpx
from openai import APIConnectionError, AuthenticationError, OpenAI, RateLimitError

from backend.config import get_settings


def get_openai_client() -> OpenAI:
    settings = get_settings()
    if not settings.openai_api_key or settings.openai_api_key.startswith("sk-your-"):
        raise ValueError(
            "OPENAI_API_KEY is not configured. Add your key to the .env file and restart the server."
        )
    kwargs: dict = {
        "api_key": settings.openai_api_key,
        "http_client": httpx.Client(verify=settings.openai_ssl_verify),
    }
    if settings.openai_base_url:
        kwargs["base_url"] = settings.openai_base_url.rstrip("/") + "/"
    return OpenAI(**kwargs)


def _handle_openai_error(exc: Exception) -> ValueError:
    if isinstance(exc, AuthenticationError):
        return ValueError("Invalid OpenAI API key. Check OPENAI_API_KEY in your .env file.")
    if isinstance(exc, APIConnectionError):
        return ValueError(
            "Cannot connect to OpenAI. Check your internet connection, VPN, or firewall settings."
        )
    if isinstance(exc, RateLimitError):
        return ValueError("OpenAI rate limit exceeded. Wait a moment and try again.")
    return ValueError(str(exc))


def embed_texts(texts: list[str]) -> list[list[float]]:
    if not texts:
        return []
    settings = get_settings()
    client = get_openai_client()
    try:
        response = client.embeddings.create(model=settings.openai_embedding_model, input=texts)
        return [item.embedding for item in response.data]
    except Exception as exc:
        raise _handle_openai_error(exc) from exc


def embed_query(text: str) -> list[float]:
    return embed_texts([text])[0]
