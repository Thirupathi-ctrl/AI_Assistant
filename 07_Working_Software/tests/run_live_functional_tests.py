#!/usr/bin/env python
"""
Run functional tests against a live running server.

Usage:
  1) Start the app:
     uvicorn backend.main:app --reload --host 0.0.0.0 --port 8000

  2) Run this script:
     python tests/run_live_functional_tests.py

Optional:
  set BASE_URL=http://localhost:8000
"""

from __future__ import annotations

import json
import os
import sys
import uuid
from pathlib import Path

import httpx

BASE_URL = os.getenv("BASE_URL", "http://localhost:8000").rstrip("/")
SAMPLE_FILE = Path(__file__).resolve().parent.parent / "sample_docs" / "Sample_Incident_Report.txt"
TIMEOUT = 120.0


class LiveFunctionalTester:
    def __init__(self) -> None:
        self.client = httpx.Client(base_url=BASE_URL, timeout=TIMEOUT)
        self.username = f"live_tester_{uuid.uuid4().hex[:8]}"
        self.password = "livepass123"
        self.failures: list[str] = []

    def check(self, name: str, condition: bool, detail: str = "") -> None:
        if condition:
            print(f"[PASS] {name}")
        else:
            message = f"[FAIL] {name}"
            if detail:
                message += f" -> {detail}"
            print(message)
            self.failures.append(message)

    def run(self) -> int:
        print(f"Running live functional tests against {BASE_URL}")
        print("-" * 60)

        self._test_health()
        self._test_auth_flow()
        self._test_document_flow()
        self._test_chat_flow()
        self._test_analysis_flow()
        self._test_pages()

        print("-" * 60)
        if self.failures:
            print(f"FAILED: {len(self.failures)} test(s)")
            for failure in self.failures:
                print(f"  - {failure}")
            return 1

        print("ALL LIVE FUNCTIONAL TESTS PASSED")
        return 0

    def _test_health(self) -> None:
        response = self.client.get("/api/health")
        self.check("Health endpoint returns 200", response.status_code == 200, response.text)
        if response.status_code == 200:
            data = response.json()
            self.check("Health status is ok", data.get("status") == "ok")
            self.check("OpenAI configured", data.get("openai_configured") is True)

    def _test_auth_flow(self) -> None:
        register = self.client.post(
            "/api/auth/register",
            json={"username": self.username, "password": self.password},
        )
        self.check("Register user", register.status_code == 201, register.text)

        login = self.client.post(
            "/api/auth/login",
            json={"username": self.username, "password": self.password},
        )
        self.check("Login user", login.status_code == 200, login.text)

        me = self.client.get("/api/auth/me")
        self.check("Authenticated /me", me.status_code == 200, me.text)

    def _test_document_flow(self) -> None:
        if not SAMPLE_FILE.exists():
            self.check("Sample file exists", False, str(SAMPLE_FILE))
            return

        with SAMPLE_FILE.open("rb") as file_handle:
            upload = self.client.post(
                "/api/documents/upload",
                files=[("files", (SAMPLE_FILE.name, file_handle, "text/plain"))],
            )

        self.check("Upload sample TXT", upload.status_code == 200, upload.text)
        if upload.status_code != 200:
            return

        payload = upload.json()
        self.check("Upload has no errors", payload.get("errors") == [])
        uploaded = payload.get("uploaded", [])
        self.check("One document uploaded", len(uploaded) == 1)

        if not uploaded:
            return

        document = uploaded[0]
        self.check("Document indexed", document.get("status") == "indexed", json.dumps(document))

        listing = self.client.get("/api/documents")
        self.check("List documents", listing.status_code == 200, listing.text)

    def _test_chat_flow(self) -> None:
        session = self.client.post("/api/chat/sessions")
        self.check("Create chat session", session.status_code == 201, session.text)
        if session.status_code != 201:
            return

        session_id = session.json()["id"]
        query = self.client.post(
            f"/api/chat/sessions/{session_id}/query",
            json={"question": "What incident was reported?"},
        )
        self.check("Chat query", query.status_code == 200, query.text)
        if query.status_code == 200:
            data = query.json()
            self.check("Chat answer present", bool(data.get("answer")))

    def _test_analysis_flow(self) -> None:
        conflicts = self.client.post("/api/analysis/conflicts")
        self.check("Conflict analysis", conflicts.status_code == 200, conflicts.text)

        summary = self.client.post("/api/analysis/executive-summary")
        self.check("Executive summary", summary.status_code == 200, summary.text)

        entities = self.client.get("/api/analysis/entities")
        self.check("Entity discovery", entities.status_code == 200, entities.text)

    def _test_pages(self) -> None:
        for route in ("/", "/dashboard", "/chat", "/analysis"):
            response = self.client.get(route)
            self.check(f"Page {route}", response.status_code == 200, response.text[:120])


def main() -> int:
    try:
        return LiveFunctionalTester().run()
    except httpx.ConnectError:
        print(f"Could not connect to {BASE_URL}")
        print("Start the server first:")
        print("  uvicorn backend.main:app --reload --host 0.0.0.0 --port 8000")
        return 2


if __name__ == "__main__":
    sys.exit(main())
