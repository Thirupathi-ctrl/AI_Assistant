# Enterprise RAG — Knowledge Discovery & Decision Assistant

AI-powered web application for enterprise knowledge discovery. Upload documents, ask natural language questions, discover related knowledge, detect conflicts, and generate executive-ready insights with source citations.

## Features

- **Document Upload** — PDF, Word, Excel, PowerPoint, TXT, Markdown
- **Semantic Search** — ChromaDB vector index with OpenAI embeddings
- **RAG Q&A** — Natural language questions with source-backed answers
- **Conflict Detection** — Identifies contradictory statements across documents
- **Executive Summary** — AI-generated strategic briefing
- **Entity Extraction** — Key topics, entities, and stakeholders
- **Basic Auth** — Username/password with per-user document isolation

## Prerequisites

- Python 3.10 or higher
- OpenAI API key

## Quick Start (Windows)

```powershell
cd 07_Working_Software

# Create virtual environment
python -m venv venv
venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Configure environment
copy .env.example .env
# Edit .env and set your OPENAI_API_KEY

# Initialize database
python -m database.init_db

# Start the server
uvicorn backend.main:app --reload --host 0.0.0.0 --port 8000
```

Open **http://localhost:8000** in your browser.

## Usage

1. **Register** a new account on the login page
2. **Upload documents** on the Dashboard (drag & drop supported)
3. Wait for documents to reach **indexed** status
4. **Ask questions** in the Q&A Chat — answers include source citations
5. **Run Analysis** for conflict detection, executive summary, and entity discovery

## Project Structure

```
07_Working_Software/
├── frontend/          # HTML, CSS, JavaScript UI
├── backend/           # FastAPI routes and configuration
├── ai/                # RAG pipeline, parsers, embeddings
├── database/          # SQLAlchemy models and init
├── data/              # Runtime storage (created automatically)
├── requirements.txt
├── .env.example
└── README.md
```

## API Documentation

With the server running, visit:

- **Swagger UI**: http://localhost:8000/docs
- **Health check**: http://localhost:8000/api/health

## Environment Variables

| Variable | Default | Description |
|----------|---------|-------------|
| `OPENAI_API_KEY` | (required) | Your OpenAI or gateway API key |
| `OPENAI_BASE_URL` | (empty) | OpenAI-compatible API base URL (e.g. `https://genailab.tcs.in/v1` for TCS GenAI Lab) |
| `OPENAI_SSL_VERIFY` | `true` | Set to `false` for corporate gateways with internal SSL certificates |
| `OPENAI_MODEL` | `gpt-4o-mini` | LLM model for Q&A and analysis |
| `OPENAI_EMBEDDING_MODEL` | `text-embedding-3-small` | Embedding model |
| `SECRET_KEY` | `change-me-in-production` | Session signing key |
| `CHUNK_SIZE` | `1000` | Text chunk size in characters |
| `CHUNK_OVERLAP` | `200` | Overlap between chunks |
| `TOP_K_RESULTS` | `8` | Number of chunks retrieved per query |

## Supported File Types

| Extension | Format |
|-----------|--------|
| `.pdf` | PDF documents |
| `.docx` | Microsoft Word |
| `.xlsx`, `.xls` | Microsoft Excel |
| `.pptx` | Microsoft PowerPoint |
| `.txt`, `.md` | Plain text / Markdown |

## Troubleshooting

**"OPENAI_API_KEY is not configured"**
- Ensure `.env` exists in `07_Working_Software/` with a valid API key
- For TCS GenAI Lab, also set `OPENAI_BASE_URL=https://genailab.tcs.in/v1`, `OPENAI_SSL_VERIFY=false`, and use model IDs from `/v1/models` (e.g. `azure/genailab-maas-gpt-4o-mini`, `azure/genailab-maas-text-embedding-3-large`)
- Restart the server after editing `.env`
- Verify configuration at `http://localhost:8000/api/health` (`openai_configured` should be `true`)

**Documents stuck in "processing"**
- Check the server console for errors
- Large documents may take 1–2 minutes to index

**Import errors when starting**
- Activate the virtual environment: `venv\Scripts\activate`
- Reinstall: `pip install -r requirements.txt`

## License

Internal enterprise use.
