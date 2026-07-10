"""Pytest fixtures for functional API tests."""

from __future__ import annotations

import json
import os
import tempfile
import uuid
from pathlib import Path
from unittest.mock import MagicMock

import pytest
from fastapi.testclient import TestClient

# Configure isolated test storage before importing the application.
_TEST_ROOT = Path(tempfile.mkdtemp(prefix="rag_func_test_"))
os.environ["DATABASE_URL"] = f"sqlite:///{_TEST_ROOT / 'test.db'}"
os.environ["UPLOAD_DIR"] = str(_TEST_ROOT / "uploads")
os.environ["CHROMA_PERSIST_DIR"] = str(_TEST_ROOT / "chroma")
os.environ["OPENAI_API_KEY"] = "sk-test-functional-key"
os.environ["SECRET_KEY"] = "test-secret-key"

from backend.main import app  # noqa: E402
from tests.fakes import InMemoryVectorStore  # noqa: E402


def _mock_chat_completion(**kwargs):
    messages = kwargs.get("messages", [])
    system = messages[0]["content"].lower() if messages else ""
    user = messages[-1]["content"].lower() if messages else ""

    if "extract structured metadata" in system:
        payload = {
            "entities": ["Knowledge Discovery Platform"],
            "topics": ["Incident Response"],
            "key_dates": ["2026-07-10"],
            "stakeholders": ["Platform Team"],
        }
    elif "detect factual conflicts" in system:
        payload = {
            "conflicts": [],
            "confidence_assessment": "No major conflicts detected in test data.",
            "summary": "Documents are aligned for functional testing.",
        }
    elif "executive summaries" in system:
        payload = {
            "executive_summary": "Functional test executive summary.",
            "key_findings": ["Upload and indexing succeeded."],
            "strategic_recommendations": ["Continue monitoring indexing performance."],
            "risks": ["Large files may increase processing time."],
            "source_documents": ["Sample_Incident_Report.txt"],
        }
    else:
        payload = {
            "answer": "Users reported slow upload processing between 10:00-11:00.",
            "confidence": "high",
            "source_refs": [1],
            "related_topics": ["incident response", "indexing"],
            "recommendations": ["Upload smaller files first for testing."],
        }

    response = MagicMock()
    response.choices = [MagicMock()]
    response.choices[0].message.content = json.dumps(payload)
    return response


def _mock_embeddings_create(**kwargs):
    inputs = kwargs.get("input", [])
    if isinstance(inputs, str):
        inputs = [inputs]
    response = MagicMock()
    response.data = [MagicMock(embedding=[0.01 * (index + 1)] * 32) for index in range(len(inputs))]
    return response


@pytest.fixture(autouse=True)
def mock_openai(monkeypatch):
    mock_client = MagicMock()
    mock_client.chat.completions.create = _mock_chat_completion
    mock_client.embeddings.create = _mock_embeddings_create
    getter = lambda: mock_client
    for target in (
        "ai.embeddings.get_openai_client",
        "ai.ingestion.get_openai_client",
        "ai.entity_extractor.get_openai_client",
        "ai.rag_pipeline.get_openai_client",
        "ai.conflict_detector.get_openai_client",
        "ai.summarizer.get_openai_client",
    ):
        monkeypatch.setattr(target, getter)


@pytest.fixture(autouse=True)
def in_memory_vector_store(monkeypatch):
    store = InMemoryVectorStore()
    getter = lambda: store
    for target in (
        "ai.retriever.get_vector_store",
        "ai.ingestion.get_vector_store",
        "ai.rag_pipeline.get_vector_store",
        "ai.conflict_detector.get_vector_store",
        "ai.summarizer.get_vector_store",
        "backend.routers.documents.get_vector_store",
    ):
        monkeypatch.setattr(target, getter)
    return store


@pytest.fixture
def client():
    with TestClient(app) as test_client:
        yield test_client


@pytest.fixture
def sample_txt_path() -> Path:
    path = Path(__file__).resolve().parent.parent / "sample_docs" / "Sample_Incident_Report.txt"
    if not path.exists():
        pytest.skip(f"Sample file not found: {path}")
    return path


@pytest.fixture
def auth_client(client: TestClient):
    username = f"tester_{uuid.uuid4().hex[:8]}"
    password = "testpass123"

    register = client.post("/api/auth/register", json={"username": username, "password": password})
    assert register.status_code == 201, register.text

    login = client.post("/api/auth/login", json={"username": username, "password": password})
    assert login.status_code == 200, login.text

    return client, {"username": username, "password": password}
