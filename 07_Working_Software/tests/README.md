# Functional Test Guide

This folder contains functional tests for the **AI Knowledge Discovery & Decision Assistant**.

Two options are available:

| Test Type | File | Needs Running Server | Needs OpenAI API |
|-----------|------|----------------------|------------------|
| Automated API tests (recommended) | `test_functional.py` | No | No (mocked) |
| Live end-to-end tests | `run_live_functional_tests.py` | Yes | Yes |

---

## 1) Automated Functional Tests (Pytest)

These tests run against the FastAPI app in-process using `TestClient`.
OpenAI calls are mocked, so no API key or network access is required.

### Install test dependencies

```powershell
cd 07_Working_Software
venv\Scripts\activate
pip install -r requirements-dev.txt
```

### Run all functional tests

Run from the project root (`07_Working_Software`):

```powershell
pytest tests/test_functional.py -v
```

If you see `ModuleNotFoundError: No module named 'backend'`, ensure you are in the project root and `pytest.ini` exists (it sets `pythonpath = .`).

### Run one specific test

```powershell
pytest tests/test_functional.py::test_chat_session_and_query -v
```

### What is covered

- Health check (`/api/health`)
- Register / login / logout / auth guard
- Document upload, list, download, delete
- Unsupported file type handling
- Chat session creation and RAG query
- Conflict analysis, executive summary, entity discovery
- Frontend page routes (`/`, `/dashboard`, `/chat`, `/analysis`)

---

## 2) Live Functional Tests (Against Running Server)

Use this when you want to validate the full stack with real OpenAI/GenAI calls.

### Step 1: Start the application

```powershell
cd 07_Working_Software
venv\Scripts\activate
uvicorn backend.main:app --reload --host 0.0.0.0 --port 8000
```

### Step 2: Run live tests (new terminal)

```powershell
cd 07_Working_Software
venv\Scripts\activate
python tests/run_live_functional_tests.py
```

Optional custom base URL:

```powershell
$env:BASE_URL = "http://localhost:8000"
python tests/run_live_functional_tests.py
```

### Expected output

```
Running live functional tests against http://localhost:8000
------------------------------------------------------------
[PASS] Health endpoint returns 200
[PASS] Register user
...
ALL LIVE FUNCTIONAL TESTS PASSED
```

---

## Troubleshooting

**`ModuleNotFoundError: No module named 'pytest'`**
- Run: `pip install -r requirements-dev.txt`

**Live test cannot connect**
- Ensure server is running on port `8000`
- Check: `http://localhost:8000/api/health`

**Live upload/chat/analysis fails**
- Verify `.env` has valid `OPENAI_API_KEY`
- For TCS GenAI Lab, set `OPENAI_BASE_URL` and `OPENAI_SSL_VERIFY=false`

**Sample file missing**
- Generate sample docs:
  `python sample_docs/generate_sample_docs.py`
