"""Application configuration loaded from environment variables."""

from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict

BASE_DIR = Path(__file__).resolve().parent.parent


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=str(BASE_DIR / ".env"),
        env_file_encoding="utf-8",
        extra="ignore",
    )

    openai_api_key: str = ""
    openai_base_url: str = ""
    openai_ssl_verify: bool = True
    openai_model: str = "gpt-4o-mini"
    openai_embedding_model: str = "text-embedding-3-small"
    secret_key: str = "change-me-in-production"
    database_url: str = f"sqlite:///{BASE_DIR / 'data' / 'app.db'}"
    chroma_persist_dir: str = str(BASE_DIR / "data" / "chroma")
    upload_dir: str = str(BASE_DIR / "data" / "uploads")
    chunk_size: int = 1000
    chunk_overlap: int = 200
    top_k_results: int = 6
    min_relevance_score: float = 0.35
    analysis_chunk_limit: int = 24
    max_context_chars: int = 32000
    max_chunk_chars: int = 800
    openai_timeout: int = 90
    embedding_batch_size: int = 64
    http_max_connections: int = 20
    session_max_age: int = 86400


def get_settings() -> Settings:
    return Settings()
