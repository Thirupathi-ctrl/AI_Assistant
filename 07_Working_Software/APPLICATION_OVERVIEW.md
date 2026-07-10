# Enterprise RAG — Application Overview

This document explains how the **Enterprise RAG Knowledge Discovery & Decision Assistant** is structured, how it starts, and how data flows through the system from upload to AI-powered answers.

---

## 1. What This Application Does

The application is an AI-powered knowledge discovery tool for enterprise documents. Users can:

| Feature | Description |
|---------|-------------|
| **Document Upload** | Upload PDF, Word, Excel, PowerPoint, TXT, and Markdown files |
| **Semantic Search** | Find relevant content using vector embeddings stored in ChromaDB |
| **RAG Q&A Chat** | Ask natural language questions and receive answers with source citations |
| **Conflict Detection** | Identify contradictory statements across uploaded documents |
| **Executive Summary** | Generate a strategic briefing from indexed content |
| **Entity Discovery** | Extract topics, entities, and stakeholders from documents |

Each user has an isolated workspace — documents, chat history, and vector indexes are scoped per user.

---

## 2. High-Level Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                        Browser (Frontend)                        │
│   index.html │ dashboard.html │ chat.html │ analysis.html     │
│              │  auth.js │ api.js │ upload.js │ chat.js          │
└────────────────────────────┬────────────────────────────────────┘
                             │ HTTP (cookies for session auth)
                             ▼
┌─────────────────────────────────────────────────────────────────┐
│                   FastAPI Backend (Port 8000)                    │
│   /api/auth  │  /api/documents  │  /api/chat  │  /api/analysis │
└──────┬───────────────┬─────────────────┬──────────────────────┘
       │               │                 │
       ▼               ▼                 ▼
┌─────────────┐  ┌─────────────┐  ┌─────────────────────────────┐
│   SQLite    │  │  ChromaDB   │  │  OpenAI / GenAI Lab API     │
│  (app.db)   │  │  (vectors)  │  │  (LLM + Embeddings)         │
└─────────────┘  └─────────────┘  └─────────────────────────────┘
       │
       ▼
┌─────────────┐
│ File System │  data/uploads/{user_id}/{document_id}/
└─────────────┘
```

### Technology Stack

| Layer | Technology |
|-------|------------|
| **Web Server** | Uvicorn (ASGI) |
| **Backend API** | FastAPI |
| **Frontend** | HTML, CSS, vanilla JavaScript |
| **Relational DB** | SQLite via SQLAlchemy |
| **Vector DB** | ChromaDB (persistent, cosine similarity) |
| **AI / LLM** | OpenAI API or compatible gateway (e.g. TCS GenAI Lab) |
| **Auth** | bcrypt password hashing + signed session cookies |
| **Document Parsing** | pypdf, python-docx, openpyxl, python-pptx |

---

## 3. How to Start the Application

### Prerequisites

- Python 3.10+
- OpenAI API key (or compatible gateway credentials)
- Virtual environment (recommended)

### Startup Steps

```powershell
cd 07_Working_Software

# Activate virtual environment
venv\Scripts\activate

# Install dependencies (first time only)
pip install -r requirements.txt

# Configure environment
copy .env.example .env
# Edit .env with your API key and model settings

# Initialize database (first time only)
python -m database.init_db

# Start the server
uvicorn backend.main:app --reload --host 0.0.0.0 --port 8000
```

### What Happens on Startup

1. **Uvicorn** loads the FastAPI app from `backend/main.py`.
2. The **startup event** calls `init_database()`, which:
   - Creates `data/uploads/`, `data/chroma/`, and `data/` directories if missing
   - Creates all SQLite tables (`users`, `documents`, `chunks`, `chat_sessions`, `messages`)
3. **Routers** are registered for auth, documents, chat, and analysis.
4. **Static files** from `frontend/` are served at `/static`.
5. **Page routes** serve HTML pages at `/`, `/dashboard`, `/chat`, and `/analysis`.

Open **http://localhost:8000** in your browser to use the app.

### Health Check

Visit **http://localhost:8000/api/health** to verify the server is running and whether OpenAI is configured (`openai_configured: true`).

---

## 4. Project Structure

```
07_Working_Software/
├── frontend/                 # User interface
│   ├── index.html            # Login / register page
│   ├── dashboard.html        # Document upload & management
│   ├── chat.html             # Q&A chat interface
│   ├── analysis.html         # Conflict detection & executive summary
│   ├── css/styles.css
│   └── js/
│       ├── api.js            # Shared fetch wrapper & helpers
│       ├── auth.js           # Login / register logic
│       ├── upload.js         # Document upload & listing
│       ├── chat.js           # Chat sessions & queries
│       └── analysis.js       # Analysis features
│
├── backend/                  # API layer
│   ├── main.py               # FastAPI app entry point
│   ├── config.py             # Settings from .env
│   ├── dependencies.py       # Auth & session helpers
│   ├── schemas/              # Pydantic request/response models
│   └── routers/
│       ├── auth.py           # Register, login, logout
│       ├── documents.py      # Upload, list, delete, reindex
│       ├── chat.py           # Chat sessions & RAG queries
│       └── analysis.py       # Conflicts, summary, entities
│
├── ai/                       # AI & document processing
│   ├── document_processor.py # Parse PDF, DOCX, XLSX, PPTX, TXT, MD
│   ├── chunker.py            # Split text into overlapping chunks
│   ├── embeddings.py         # OpenAI embedding API client
│   ├── retriever.py          # ChromaDB vector store & search
│   ├── ingestion.py          # Full indexing pipeline
│   ├── rag_pipeline.py       # RAG Q&A orchestration
│   ├── conflict_detector.py  # Cross-document conflict analysis
│   ├── summarizer.py         # Executive summary generation
│   ├── entity_extractor.py   # Metadata extraction during indexing
│   └── prompts.py            # LLM prompt templates
│
├── database/
│   ├── models.py             # SQLAlchemy ORM models
│   ├── db.py                 # Database engine & session
│   └── init_db.py            # Table & directory initialization
│
├── data/                     # Runtime storage (auto-created)
│   ├── app.db                # SQLite database
│   ├── chroma/               # ChromaDB vector index
│   └── uploads/              # Uploaded files per user
│
├── .env                      # Environment configuration
├── requirements.txt
└── README.md
```

---

## 5. Authentication Flow

The app uses **cookie-based session authentication** with no JWT in the browser.

```mermaid
sequenceDiagram
    participant User
    participant Frontend
    participant API
    participant SQLite

    User->>Frontend: Register / Login
    Frontend->>API: POST /api/auth/register or /login
    API->>SQLite: Create user / verify password (bcrypt)
    API->>Frontend: Set httponly session cookie
    Frontend->>API: Subsequent requests (cookie auto-sent)
    API->>API: Decode signed token → user_id
    API->>SQLite: Load user, enforce per-user isolation
```

### Key Details

- Passwords are hashed with **bcrypt** before storage.
- Session tokens are signed with **itsdangerous** using `SECRET_KEY` from `.env`.
- Cookies are `httponly`, `samesite=lax`, and expire after 24 hours.
- All protected API routes use `get_current_user` dependency — unauthenticated requests return HTTP 401.
- The frontend redirects to `/` on 401 responses.

---

## 6. Document Upload & Indexing Flow

When a user uploads a document, the system runs a full ingestion pipeline synchronously during the upload request.

```mermaid
flowchart TD
    A[User uploads file] --> B[POST /api/documents/upload]
    B --> C[Save file to disk]
    C --> D[Parse document text]
    D --> E[Split into chunks]
    E --> F[Extract entities/topics via LLM]
    F --> G[Generate embeddings via OpenAI]
    G --> H[Store vectors in ChromaDB]
    H --> I[Save chunk records in SQLite]
    I --> J[Mark document as indexed]
```

### Step-by-Step

1. **Upload** — File is received via multipart form upload.
2. **Validation** — File type and OpenAI API key are checked.
3. **Database record** — A `Document` row is created with status `processing`.
4. **File storage** — Saved to `data/uploads/{user_id}/{document_id}/{filename}`.
5. **Parsing** — `document_processor.py` extracts text by format:
   - PDF → page-by-page text
   - DOCX → paragraphs
   - XLSX/XLS → sheet cells
   - PPTX → slide text
   - TXT/MD → raw text
6. **Chunking** — Text is split into ~1000-character chunks with 200-character overlap (`chunker.py`).
7. **Metadata extraction** — LLM extracts entities, topics, stakeholders (`entity_extractor.py`).
8. **Embedding** — Each chunk is embedded using the configured embedding model.
9. **Vector storage** — Embeddings + metadata stored in ChromaDB, scoped by `user_id`.
10. **SQLite chunks** — Chunk records saved with `chroma_id` references.
11. **Status update** — Document status set to `indexed` (or `failed` on error).

### Document Statuses

| Status | Meaning |
|--------|---------|
| `processing` | Upload received, indexing in progress |
| `indexed` | Successfully parsed, chunked, and embedded |
| `failed` | Error during parsing or embedding (see `error_message`) |

---

## 7. RAG Q&A Chat Flow

The chat feature uses **Retrieval-Augmented Generation (RAG)** to answer questions from the user's documents.

```mermaid
sequenceDiagram
    participant User
    participant Chat API
    participant ChromaDB
    participant OpenAI
    participant SQLite

    User->>Chat API: POST /api/chat/sessions/{id}/query
    Chat API->>SQLite: Save user message
    Chat API->>ChromaDB: Semantic search (top 8 chunks)
    ChromaDB-->>Chat API: Relevant chunks with scores
    Chat API->>OpenAI: Question + retrieved context
    OpenAI-->>Chat API: JSON answer with source refs
    Chat API->>SQLite: Save assistant message + sources
    Chat API-->>User: Answer, citations, confidence
```

### RAG Pipeline Details

1. **Embed the question** — User's question is converted to a vector.
2. **Retrieve** — ChromaDB returns the top `TOP_K_RESULTS` (default: 8) most similar chunks, filtered by `user_id`.
3. **Build context** — Retrieved chunks are formatted with document name, page number, and relevance score.
4. **LLM call** — GPT model receives a system prompt + user prompt with question and context.
5. **Structured response** — LLM returns JSON with answer, confidence, source references, related topics, and recommendations.
6. **Source mapping** — Source references are mapped back to actual document chunks for citations.
7. **Persistence** — Both user and assistant messages are stored in the chat session.

If no relevant chunks are found, the system returns a helpful message suggesting the user upload related documents.

---

## 8. Analysis Features

### Conflict Detection

- **Endpoint:** `POST /api/analysis/conflicts`
- Retrieves up to 40 document chunks from the user's vector store.
- Sends them to the LLM with a conflict-detection prompt.
- Returns conflicting statement pairs with severity, sources, and explanations.

### Executive Summary

- **Endpoint:** `POST /api/analysis/executive-summary`
- Retrieves up to 50 chunks across the user's documents.
- LLM generates a strategic summary with key findings, recommendations, risks, and source documents.

### Entity Discovery

- **Endpoint:** `GET /api/analysis/entities`
- Aggregates entities, topics, and stakeholders extracted during document indexing.
- No additional LLM call — reads from stored `metadata_json` on each indexed document.

---

## 9. Data Storage

### SQLite (`data/app.db`)

| Table | Purpose |
|-------|---------|
| `users` | User accounts and password hashes |
| `documents` | Uploaded file metadata, status, extracted metadata |
| `chunks` | Text chunks with ChromaDB ID references |
| `chat_sessions` | Chat conversation sessions per user |
| `messages` | Individual chat messages with sources and metadata |

### ChromaDB (`data/chroma/`)

- Single collection: `enterprise_knowledge`
- Stores document chunk embeddings with metadata: `user_id`, `document_id`, `document_name`, `page_number`, `chunk_index`
- Uses cosine similarity for semantic search
- Per-user isolation via metadata filters on every query

### File System (`data/uploads/`)

```
data/uploads/
└── {user_id}/
    └── {document_id}/
        └── {original_filename}
```

---

## 10. API Endpoints Summary

### Authentication (`/api/auth`)

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/register` | Create a new user account |
| POST | `/login` | Authenticate and set session cookie |
| POST | `/logout` | Clear session cookie |
| GET | `/me` | Get current logged-in user |

### Documents (`/api/documents`)

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/upload` | Upload one or more files |
| GET | `/` | List user's documents |
| GET | `/{id}` | Get document details |
| GET | `/{id}/download` | Download original file |
| POST | `/{id}/reindex` | Re-process and re-embed a document |
| DELETE | `/{id}` | Delete document, chunks, and vectors |

### Chat (`/api/chat`)

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/sessions` | Create a new chat session |
| GET | `/sessions` | List user's chat sessions |
| GET | `/sessions/{id}/messages` | Get messages in a session |
| POST | `/sessions/{id}/query` | Ask a question (RAG) |

### Analysis (`/api/analysis`)

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/conflicts` | Detect cross-document conflicts |
| POST | `/executive-summary` | Generate executive briefing |
| GET | `/entities` | List extracted entities and topics |

### System

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/health` | Server health and OpenAI config status |
| GET | `/docs` | Swagger API documentation |

---

## 11. Environment Configuration

Key settings in `.env`:

| Variable | Purpose |
|----------|---------|
| `OPENAI_API_KEY` | API key for LLM and embeddings (required) |
| `OPENAI_BASE_URL` | Custom API gateway URL (e.g. TCS GenAI Lab) |
| `OPENAI_SSL_VERIFY` | Set `false` for corporate gateways with internal certs |
| `OPENAI_MODEL` | LLM model for Q&A and analysis |
| `OPENAI_EMBEDDING_MODEL` | Model for vector embeddings |
| `SECRET_KEY` | Session cookie signing key |
| `CHUNK_SIZE` | Text chunk size in characters (default: 1000) |
| `CHUNK_OVERLAP` | Overlap between chunks (default: 200) |
| `TOP_K_RESULTS` | Chunks retrieved per query (default: 8) |

---

## 12. User Journey (End-to-End)

```
1. Open http://localhost:8000
         │
         ▼
2. Register or log in
         │
         ▼
3. Go to Dashboard → Upload documents
         │
         ▼
4. Wait for status = "indexed"
         │
         ├──► Chat: Ask questions → Get cited answers
         │
         └──► Analysis: Run conflict detection, executive summary, view entities
```

---

## 13. Supported File Types

| Extension | Parser |
|-----------|--------|
| `.pdf` | pypdf (page-by-page) |
| `.docx` | python-docx |
| `.xlsx`, `.xls` | openpyxl |
| `.pptx` | python-pptx |
| `.txt`, `.md` | Direct text read |

---

## 14. Security Model

- **Per-user isolation** — Documents, vectors, and chat data are filtered by `user_id` on every operation.
- **Password security** — bcrypt hashing with salt.
- **Session security** — Signed, time-limited, httponly cookies.
- **No API key in frontend** — OpenAI credentials exist only on the server in `.env`.
- **File access control** — Users can only access their own uploaded files.

---

## 15. Troubleshooting Quick Reference

| Issue | What to Check |
|-------|---------------|
| `openai_configured: false` | Set valid `OPENAI_API_KEY` in `.env` and restart server |
| Documents stuck in `processing` | Check server console for errors; large files may take 1–2 minutes |
| No search results in chat | Ensure documents show `indexed` status |
| SSL / connection errors | Set `OPENAI_SSL_VERIFY=false` for corporate gateways |
| Import errors on start | Activate venv: `venv\Scripts\activate` |

---

*This document describes the application as of the current working deployment. For setup instructions, see [README.md](README.md).*
