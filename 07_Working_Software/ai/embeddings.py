"""OpenAI embedding service."""

import httpx
from openai import APIConnectionError, AuthenticationError, OpenAI, RateLimitError

from backend.config import get_settings

_openai_client: OpenAI | None = None


def get_openai_client() -> OpenAI:
    global _openai_client
    if _openai_client is not None:
        return _openai_client

    settings = get_settings()
    if not settings.openai_api_key or settings.openai_api_key.startswith("sk-your-"):
        raise ValueError(
            "OPENAI_API_KEY is not configured. Add your key to the .env file and restart the server."
        )

    http_client = httpx.Client(
        verify=settings.openai_ssl_verify,
        timeout=httpx.Timeout(settings.openai_timeout, connect=10.0),
        limits=httpx.Limits(
            max_connections=settings.http_max_connections,
            max_keepalive_connections=10,
        ),
    )
    kwargs: dict = {
        "api_key": settings.openai_api_key,
        "http_client": http_client,
    }
    if settings.openai_base_url:
        kwargs["base_url"] = settings.openai_base_url.rstrip("/") + "/"
    _openai_client = OpenAI(**kwargs)
    return _openai_client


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
    batch_size = max(1, settings.embedding_batch_size)
    all_embeddings: list[list[float]] = []

    try:
        for start in range(0, len(texts), batch_size):
            batch = texts[start : start + batch_size]
            response = client.embeddings.create(model=settings.openai_embedding_model, input=batch)
            all_embeddings.extend(item.embedding for item in response.data)
        return all_embeddings
    except Exception as exc:
        raise _handle_openai_error(exc) from exc


def embed_query(text: str) -> list[float]:
    return embed_texts([text])[0]
