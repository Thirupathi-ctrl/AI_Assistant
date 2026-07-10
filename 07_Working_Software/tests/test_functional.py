"""Functional tests for Enterprise RAG API endpoints."""

from __future__ import annotations

from pathlib import Path

from fastapi.testclient import TestClient


def test_health_check(client: TestClient):
    response = client.get("/api/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "ok"
    assert data["openai_configured"] is True


def test_register_login_logout_flow(client: TestClient):
    username = "func_user_login"
    password = "secret123"

    register = client.post("/api/auth/register", json={"username": username, "password": password})
    assert register.status_code == 201
    assert register.json()["username"] == username

    duplicate = client.post("/api/auth/register", json={"username": username, "password": password})
    assert duplicate.status_code == 400

    bad_login = client.post("/api/auth/login", json={"username": username, "password": "wrong-password"})
    assert bad_login.status_code == 401

    login = client.post("/api/auth/login", json={"username": username, "password": password})
    assert login.status_code == 200

    me = client.get("/api/auth/me")
    assert me.status_code == 200
    assert me.json()["username"] == username

    logout = client.post("/api/auth/logout")
    assert logout.status_code == 200

    me_after_logout = client.get("/api/auth/me")
    assert me_after_logout.status_code == 401


def test_protected_routes_require_auth(client: TestClient):
    assert client.get("/api/documents").status_code == 401
    assert client.get("/api/chat/sessions").status_code == 401
    assert client.post("/api/analysis/conflicts").status_code == 401


def test_upload_list_and_delete_document(auth_client, sample_txt_path: Path):
    client, _ = auth_client

    with sample_txt_path.open("rb") as file_handle:
        upload = client.post(
            "/api/documents/upload",
            files=[("files", (sample_txt_path.name, file_handle, "text/plain"))],
        )

    assert upload.status_code == 200, upload.text
    payload = upload.json()
    assert payload["errors"] == []
    assert len(payload["uploaded"]) == 1

    document = payload["uploaded"][0]
    assert document["filename"] == sample_txt_path.name
    assert document["status"] == "indexed", document.get("error_message")
    document_id = document["id"]

    listing = client.get("/api/documents")
    assert listing.status_code == 200
    assert any(item["id"] == document_id for item in listing.json())

    detail = client.get(f"/api/documents/{document_id}")
    assert detail.status_code == 200
    assert detail.json()["status"] == "indexed"

    download = client.get(f"/api/documents/{document_id}/download")
    assert download.status_code == 200
    assert "INCIDENT REPORT" in download.text

    deleted = client.delete(f"/api/documents/{document_id}")
    assert deleted.status_code == 200

    missing = client.get(f"/api/documents/{document_id}")
    assert missing.status_code == 404


def test_upload_unsupported_file_type(auth_client):
    client, _ = auth_client

    upload = client.post(
        "/api/documents/upload",
        files=[("files", ("bad_file.xyz", b"dummy", "application/octet-stream"))],
    )
    assert upload.status_code == 200
    payload = upload.json()
    assert payload["uploaded"] == []
    assert len(payload["errors"]) == 1


def test_chat_session_and_query(auth_client, sample_txt_path: Path):
    client, _ = auth_client

    with sample_txt_path.open("rb") as file_handle:
        upload = client.post(
            "/api/documents/upload",
            files=[("files", (sample_txt_path.name, file_handle, "text/plain"))],
        )
    assert upload.status_code == 200

    session = client.post("/api/chat/sessions")
    assert session.status_code == 201
    session_id = session.json()["id"]

    sessions = client.get("/api/chat/sessions")
    assert sessions.status_code == 200
    assert any(item["id"] == session_id for item in sessions.json())

    query = client.post(
        f"/api/chat/sessions/{session_id}/query",
        json={"question": "What incident was reported?"},
    )
    assert query.status_code == 200, query.text
    answer = query.json()
    assert "answer" in answer
    assert answer["confidence"] in {"low", "medium", "high"}
    assert isinstance(answer["sources"], list)

    messages = client.get(f"/api/chat/sessions/{session_id}/messages")
    assert messages.status_code == 200
    assert len(messages.json()) >= 2


def test_analysis_endpoints(auth_client, sample_txt_path: Path):
    client, _ = auth_client

    with sample_txt_path.open("rb") as file_handle:
        upload = client.post(
            "/api/documents/upload",
            files=[("files", (sample_txt_path.name, file_handle, "text/plain"))],
        )
    assert upload.status_code == 200

    conflicts = client.post("/api/analysis/conflicts")
    assert conflicts.status_code == 200, conflicts.text
    conflict_data = conflicts.json()
    assert "conflicts" in conflict_data
    assert "summary" in conflict_data

    summary = client.post("/api/analysis/executive-summary")
    assert summary.status_code == 200, summary.text
    summary_data = summary.json()
    assert summary_data["executive_summary"]
    assert isinstance(summary_data["key_findings"], list)

    entities = client.get("/api/analysis/entities")
    assert entities.status_code == 200, entities.text
    entity_data = entities.json()
    assert isinstance(entity_data["entities"], list)
    assert isinstance(entity_data["topics"], list)
    assert isinstance(entity_data["stakeholders"], list)


def test_static_pages_are_served(client: TestClient):
    for route in ("/", "/dashboard", "/chat", "/analysis"):
        response = client.get(route)
        assert response.status_code == 200
        assert "text/html" in response.headers.get("content-type", "")
