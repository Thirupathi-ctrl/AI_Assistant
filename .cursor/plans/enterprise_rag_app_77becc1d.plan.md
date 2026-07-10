---
name: Enterprise RAG App
overview: Build a locally runnable Enterprise Knowledge Discovery & Decision Assistant with FastAPI backend, HTML/CSS/JS frontend, OpenAI-powered RAG pipeline, ChromaDB vector search, SQLite metadata store, and basic username/password auth. Scaffold folders 01–06 and 08–10 with PROMPT.md templates only.
todos:
  - id: scaffold-structure
    content: Create full folder tree (01-10) with PROMPT.md templates in non-software folders
    status: completed
  - id: backend-foundation
    content: "Build FastAPI app: config.py, SQLite models, auth (register/login/session), health endpoint"
    status: completed
  - id: document-ingestion
    content: Implement upload API, parsers (PDF/DOCX/XLSX/PPTX), chunker, ChromaDB indexing, entity extraction
    status: completed
  - id: rag-pipeline
    content: Build embeddings service, retriever, RAG pipeline with structured prompts and source citations
    status: completed
  - id: chat-api
    content: Implement chat sessions/messages API wired to RAG pipeline
    status: completed
  - id: analysis-features
    content: Add conflict detector and executive summary generator with dedicated API routes
    status: completed
  - id: frontend-ui
    content: "Build HTML/CSS/JS screens: login, dashboard (upload), chat (Q&A + sources), analysis panel"
    status: completed
  - id: docs-and-run
    content: Add requirements.txt, .env.example, .gitignore, README with Windows local run instructions
    status: completed
isProject: false
---

# Enterprise RAG Knowledge Discovery App — Implementation Plan

## Goal

Deliver a **working local web application** under `[07_Working_Software/](07_Working_Software/)` that implements the full RAG workflow you described: document upload → parsing → embedding → semantic search → LLM synthesis → conflict detection → source-backed answers and recommendations. Other top-level folders (`01`–`06`, `08`–`10`) will be **scaffolded with `PROMPT.md` templates only** (no generated docs in this pass).

## Tech Stack


| Layer        | Choice                                            | Rationale                                     |
| ------------ | ------------------------------------------------- | --------------------------------------------- |
| Backend      | **FastAPI**                                       | Async, OpenAPI docs, easy static file serving |
| Frontend     | **HTML + CSS + vanilla JS**                       | No build step; runs locally via FastAPI       |
| LLM          | **OpenAI** (`gpt-4o-mini` default, configurable)  | User has API key                              |
| Embeddings   | **OpenAI** `text-embedding-3-small`               | Cost-effective, high quality                  |
| Vector store | **ChromaDB** (local persistent)                   | Zero infra; works offline after setup         |
| Metadata DB  | **SQLite + SQLAlchemy**                           | Users, documents, chunks, chat sessions       |
| Auth         | **Session cookies + bcrypt**                      | Basic username/password isolation             |
| Doc parsing  | `pypdf`, `python-docx`, `openpyxl`, `python-pptx` | Covers PDF, Word, Excel, PPT                  |


## High-Level Architecture

```mermaid
flowchart TB
    subgraph frontend [Frontend_HTML_CSS_JS]
        Login[Login_Register]
        Upload[Document_Upload]
        Chat[Chat_QA]
        Analysis[Analysis_Panel]
    end

    subgraph backend [FastAPI_Backend]
        AuthAPI[Auth_Routes]
        DocAPI[Document_Routes]
        ChatAPI[Chat_Routes]
        AnalysisAPI[Analysis_Routes]
    end

    subgraph ai [AI_Pipeline]
        Parser[Document_Processor]
        Chunker[Text_Chunker]
        Embedder[Embedding_Service]
        Retriever[Semantic_Retriever]
        Synthesizer[LLM_Synthesizer]
        ConflictEngine[Conflict_Detector]
    end

    subgraph storage [Storage]
        SQLite[(SQLite_Metadata)]
        Chroma[(ChromaDB_Vectors)]
        Files[Local_File_Store]
    end

    frontend --> backend
    DocAPI --> Parser --> Chunker --> Embedder --> Chroma
    DocAPI --> Files
    DocAPI --> SQLite
    ChatAPI --> Retriever --> Chroma
    ChatAPI --> Synthesizer
    AnalysisAPI --> ConflictEngine
    AuthAPI --> SQLite
```



## RAG Workflow (Implementation Order)

```mermaid
sequenceDiagram
    participant User
    participant API as FastAPI
    participant Proc as DocumentProcessor
    participant DB as SQLite
    participant Vec as ChromaDB
    participant LLM as OpenAI

    User->>API: Upload documents
    API->>Proc: Parse PDF/DOCX/XLSX/PPTX
    Proc->>Proc: Chunk text with overlap
    Proc->>LLM: Extract entities/topics metadata
    Proc->>LLM: Generate embeddings
    Proc->>Vec: Store vectors + metadata
    Proc->>DB: Store document + chunk records

    User->>API: Ask natural language question
    API->>LLM: Embed query
    API->>Vec: Semantic search top-k chunks
    API->>LLM: RAG prompt with retrieved context
    LLM-->>API: Answer + citations
    API->>LLM: Conflict detection pass
    LLM-->>API: Conflicts + recommendations
    API-->>User: Summary, sources, next steps
```



## Project Structure

```
AI_Assistant/
├── 01_Functional_Requirements/PROMPT.md
├── 02_Architecture/PROMPT.md
├── 03_Database/PROMPT.md
├── 04_SSD/PROMPT.md
├── 05_UI_UX/PROMPT.md
├── 06_SPECS/PROMPT.md
├── 07_Working_Software/
│   ├── frontend/
│   │   ├── index.html          # Login / redirect
│   │   ├── dashboard.html      # Upload + document list
│   │   ├── chat.html           # Q&A interface
│   │   ├── analysis.html       # Conflicts + executive summary
│   │   ├── css/styles.css
│   │   └── js/
│   │       ├── api.js          # Fetch wrapper + auth
│   │       ├── auth.js
│   │       ├── upload.js
│   │       ├── chat.js
│   │       └── analysis.js
│   ├── backend/
│   │   ├── main.py             # FastAPI app entry
│   │   ├── config.py           # Settings from .env
│   │   ├── dependencies.py     # Auth dependency injection
│   │   ├── routers/
│   │   │   ├── auth.py
│   │   │   ├── documents.py
│   │   │   ├── chat.py
│   │   │   └── analysis.py
│   │   └── schemas/            # Pydantic request/response models
│   ├── ai/
│   │   ├── document_processor.py
│   │   ├── chunker.py
│   │   ├── embeddings.py
│   │   ├── entity_extractor.py
│   │   ├── retriever.py
│   │   ├── rag_pipeline.py
│   │   ├── conflict_detector.py
│   │   ├── summarizer.py
│   │   └── prompts.py          # All LLM prompt templates
│   ├── database/
│   │   ├── db.py               # SQLAlchemy engine + session
│   │   ├── models.py           # User, Document, Chunk, ChatSession, Message
│   │   └── init_db.py
│   ├── data/                   # Runtime (gitignored): uploads, chroma, sqlite
│   ├── .env.example
│   ├── requirements.txt
│   └── README.md
├── 08_Testing/PROMPT.md
├── 09_Traceability/PROMPT.md
└── 10_Code_Quality_Agent/PROMPT.md
```

## Core Backend Modules

### 1. Configuration (`[backend/config.py](07_Working_Software/backend/config.py)`)

Load from `.env`:

```env
OPENAI_API_KEY=sk-...
OPENAI_MODEL=gpt-4o-mini
OPENAI_EMBEDDING_MODEL=text-embedding-3-small
SECRET_KEY=change-me-in-production
DATABASE_URL=sqlite:///./data/app.db
CHROMA_PERSIST_DIR=./data/chroma
UPLOAD_DIR=./data/uploads
CHUNK_SIZE=1000
CHUNK_OVERLAP=200
TOP_K_RESULTS=8
```

### 2. Document Processing (`[ai/document_processor.py](07_Working_Software/ai/document_processor.py)`)

- Accept: `.pdf`, `.docx`, `.xlsx`, `.xls`, `.pptx`, `.txt`, `.md`
- Extract text per page/slide/sheet; preserve structure markers (`[Page 3]`, `[Sheet: Budget]`)
- Reject unsupported types with clear error messages
- Store original file under `data/uploads/{user_id}/{doc_id}/`

### 3. Chunking (`[ai/chunker.py](07_Working_Software/ai/chunker.py)`)

- Recursive character splitting: 1000 chars, 200 overlap (configurable)
- Attach metadata to each chunk: `document_id`, `document_name`, `page_number`, `chunk_index`, `user_id`

### 4. Embeddings + Vector Index (`[ai/embeddings.py](07_Working_Software/ai/embeddings.py)`, `[ai/retriever.py](07_Working_Software/ai/retriever.py)`)

- Batch embed chunks via OpenAI
- Store in ChromaDB collection per user (namespace isolation via `user_id` filter)
- Query: embed user question → cosine similarity → return top-k chunks with scores

### 5. RAG Pipeline (`[ai/rag_pipeline.py](07_Working_Software/ai/rag_pipeline.py)`)

Single orchestration function that returns a structured response:

```python
{
  "answer": "...",
  "confidence": "high|medium|low",
  "sources": [{"document_id", "document_name", "page", "excerpt", "relevance_score"}],
  "related_topics": [...],
  "recommendations": [...],
  "executive_summary": "..."  # when requested
}
```

Prompt design in `[ai/prompts.py](07_Working_Software/ai/prompts.py)`:

- System prompt: enterprise analyst assistant; cite sources using `[Source N]` markers
- User prompt: question + numbered retrieved chunks
- Require JSON-structured output for reliable parsing

### 6. Conflict Detection (`[ai/conflict_detector.py](07_Working_Software/ai/conflict_detector.py)`)

- Triggered on Q&A response or dedicated "Analyze All Documents" action
- Second LLM pass: compare retrieved chunks across documents
- Return: `{conflicts: [{statement_a, source_a, statement_b, source_b, severity, explanation}], confidence_assessment}`

### 7. Entity Extraction (`[ai/entity_extractor.py](07_Working_Software/ai/entity_extractor.py)`)

- On document ingest: LLM extracts entities, topics, key dates, stakeholders
- Stored in SQLite `document_metadata` JSON column for discovery UI

## API Endpoints


| Method | Route                              | Purpose                              |
| ------ | ---------------------------------- | ------------------------------------ |
| POST   | `/api/auth/register`               | Create user (bcrypt hash)            |
| POST   | `/api/auth/login`                  | Session cookie                       |
| POST   | `/api/auth/logout`                 | Clear session                        |
| GET    | `/api/auth/me`                     | Current user                         |
| POST   | `/api/documents/upload`            | Multi-file upload + async processing |
| GET    | `/api/documents`                   | List user's documents + status       |
| GET    | `/api/documents/{id}`              | Document detail + metadata           |
| DELETE | `/api/documents/{id}`              | Remove doc, chunks, vectors          |
| GET    | `/api/documents/{id}/download`     | Download original file               |
| POST   | `/api/chat/sessions`               | New chat session                     |
| GET    | `/api/chat/sessions`               | List sessions                        |
| POST   | `/api/chat/sessions/{id}/query`    | Ask question (RAG)                   |
| GET    | `/api/chat/sessions/{id}/messages` | Chat history                         |
| POST   | `/api/analysis/conflicts`          | Cross-document conflict scan         |
| POST   | `/api/analysis/executive-summary`  | Generate exec summary from all docs  |
| GET    | `/api/health`                      | Health check                         |


Document processing will run **synchronously on upload** for MVP (acceptable for local dev with typical analyst doc sets). Status field: `processing` → `indexed` → `failed`.

## Database Schema (SQLite)

Key tables in `[database/models.py](07_Working_Software/database/models.py)`:

- **users** — `id`, `username`, `password_hash`, `created_at`
- **documents** — `id`, `user_id`, `filename`, `file_type`, `file_path`, `status`, `page_count`, `metadata_json`, `created_at`
- **chunks** — `id`, `document_id`, `chunk_index`, `content`, `page_number`, `chroma_id`
- **chat_sessions** — `id`, `user_id`, `title`, `created_at`
- **messages** — `id`, `session_id`, `role`, `content`, `sources_json`, `created_at`

## Frontend Screens

### Login / Register (`[frontend/index.html](07_Working_Software/frontend/index.html)`)

- Simple form; redirect to dashboard on success

### Dashboard (`[frontend/dashboard.html](07_Working_Software/frontend/dashboard.html)`)

- Drag-and-drop multi-file upload
- Document table: name, type, status, pages, upload date, delete
- "Start Analysis" button → chat or analysis view

### Chat / Q&A (`[frontend/chat.html](07_Working_Software/frontend/chat.html)`)

- Session sidebar + message thread
- Input box for natural language questions
- Each AI response shows:
  - Answer text
  - Expandable **Sources** panel (document name, page, excerpt, relevance %)
  - **Recommendations** list
  - **Confidence** badge

### Analysis (`[frontend/analysis.html](07_Working_Software/frontend/analysis.html)`)

- **Conflict Report** table (statement pairs, sources, severity)
- **Executive Summary** card (generated on demand)
- **Key Entities & Topics** from indexed documents

UI style: clean enterprise look — neutral palette, card layout, responsive CSS, no framework dependency.

## Auth Flow

- Register: hash password with `bcrypt`, store in SQLite
- Login: verify hash, set `HttpOnly` session cookie (signed with `SECRET_KEY` via `itsdangerous`)
- All `/api/*` routes (except auth + health) require valid session
- Documents and Chroma collections filtered by `user_id` — users only see their own knowledge base

## PROMPT.md Scaffold (Folders 01–06, 08–10)

Each folder gets a single `[PROMPT.md](01_Functional_Requirements/PROMPT.md)` following your template format:

```markdown
# AI Generation Instructions

## Objective
Generate a production-ready [deliverable name] for an Enterprise RAG application.

## Include
- [folder-specific bullet list]

## Formatting
- Markdown / appropriate format
- Enterprise documentation standard
- Numbered sections
- Tables where appropriate
- Traceability IDs

## Quality
- Production ready
- No placeholder text
- Consistent terminology
- Developer ready
```

Folder-specific "Include" sections will match your spec (e.g., `01` → FRD, personas, user stories; `02` → architecture diagrams descriptions; `06` → API specs YAML).

## Key Dependencies (`[requirements.txt](07_Working_Software/requirements.txt)`)

```
fastapi
uvicorn[standard]
python-multipart
python-dotenv
openai
chromadb
sqlalchemy
bcrypt
itsdangerous
pypdf
python-docx
openpyxl
python-pptx
aiofiles
pydantic-settings
```

## Local Run Instructions (README)

```bash
cd 07_Working_Software
python -m venv venv
venv\Scripts\activate        # Windows
pip install -r requirements.txt
copy .env.example .env       # add OPENAI_API_KEY
python -m database.init_db
uvicorn backend.main:app --reload --host 0.0.0.0 --port 8000
```

Open `http://localhost:8000` → register → upload docs → ask questions.

## Implementation Phases

### Phase 1 — Foundation

- Project scaffold (all folders + PROMPT.md templates)
- FastAPI app, config, SQLite models, auth routes
- Static frontend shell (login, dashboard)

### Phase 2 — Document Ingestion

- Upload API + file storage
- Document parsers for all supported formats
- Chunking + ChromaDB indexing + entity extraction

### Phase 3 — RAG Q&A

- Chat sessions API
- Retriever + RAG pipeline + structured LLM responses
- Chat UI with source citations

### Phase 4 — Decision Support

- Conflict detection engine
- Executive summary generator
- Analysis page UI

### Phase 5 — Polish

- Error handling, loading states, processing status polling
- README with setup steps
- `.gitignore` for `data/`, `.env`, `venv/`

## Out of Scope (This Pass)

- Email (`.eml`/`.msg`) parsing — can be added later via `extract-msg`
- Folders `01`–`06`, `08`–`10` populated documentation (only PROMPT.md scaffolds)
- Docker deployment, CI/CD, production hardening (HTTPS, rate limiting)
- OCR for scanned PDFs (would need `pytesseract` + `pdf2image`)
- Real-time streaming LLM responses (nice-to-have; can add SSE later)

## Risks and Mitigations


| Risk                      | Mitigation                                                  |
| ------------------------- | ----------------------------------------------------------- |
| Large files slow indexing | Show processing status; chunk in batches                    |
| LLM hallucination         | Strict RAG prompt: "answer only from context"; cite sources |
| OpenAI rate limits        | Batch embeddings; retry with exponential backoff            |
| ChromaDB Windows paths    | Use absolute paths in config; test on your OS               |


## Success Criteria

- User can register, login, upload PDF/DOCX/XLSX/PPTX
- Documents are indexed and searchable within ~1–2 min for typical sets
- Natural language questions return answers with clickable source references
- Conflict analysis highlights contradictory statements across documents
- Executive summary generated from full knowledge base
- App runs locally with only `OPENAI_API_KEY` in `.env`

