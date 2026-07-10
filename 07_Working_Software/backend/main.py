"""FastAPI application entry point."""

from pathlib import Path

from fastapi import FastAPI
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from backend.config import get_settings
from backend.routers import analysis, auth, chat, documents
from backend.schemas import HealthResponse
from database.init_db import init_database

BASE_DIR = Path(__file__).resolve().parent.parent
FRONTEND_DIR = BASE_DIR / "frontend"

app = FastAPI(
    title="Enterprise RAG Knowledge Discovery",
    description="AI-powered knowledge discovery and decision support system",
    version="1.0.0",
)

app.include_router(auth.router)
app.include_router(documents.router)
app.include_router(chat.router)
app.include_router(analysis.router)

app.mount("/static", StaticFiles(directory=str(FRONTEND_DIR)), name="static")


@app.on_event("startup")
def on_startup():
    init_database()


@app.get("/api/health", response_model=HealthResponse)
def health():
    settings = get_settings()
    key = settings.openai_api_key
    configured = bool(key) and not key.startswith("sk-your-")
    return HealthResponse(
        status="ok",
        openai_configured=configured,
    )


@app.get("/")
def root():
    return FileResponse(FRONTEND_DIR / "index.html")


@app.get("/dashboard")
def dashboard_page():
    return FileResponse(FRONTEND_DIR / "dashboard.html")


@app.get("/chat")
def chat_page():
    return FileResponse(FRONTEND_DIR / "chat.html")


@app.get("/analysis")
def analysis_page():
    return FileResponse(FRONTEND_DIR / "analysis.html")
