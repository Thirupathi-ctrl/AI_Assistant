"""Pydantic request/response schemas."""

from datetime import datetime
from typing import Any

from pydantic import BaseModel, Field


class RegisterRequest(BaseModel):
    username: str = Field(min_length=3, max_length=150)
    password: str = Field(min_length=6, max_length=128)


class LoginRequest(BaseModel):
    username: str
    password: str


class UserResponse(BaseModel):
    id: int
    username: str
    created_at: datetime

    model_config = {"from_attributes": True}


class DocumentResponse(BaseModel):
    id: int
    filename: str
    file_type: str
    status: str
    page_count: int
    metadata_json: str | None = None
    error_message: str | None = None
    created_at: datetime

    model_config = {"from_attributes": True}


class SourceItem(BaseModel):
    document_id: int
    document_name: str
    page: int | None = None
    excerpt: str
    relevance_score: float


class ChatQueryRequest(BaseModel):
    question: str = Field(min_length=1, max_length=4000)


class ChatQueryResponse(BaseModel):
    answer: str
    confidence: str
    sources: list[SourceItem]
    related_topics: list[str]
    recommendations: list[str]


class ChatSessionResponse(BaseModel):
    id: int
    title: str
    created_at: datetime

    model_config = {"from_attributes": True}


class MessageResponse(BaseModel):
    id: int
    role: str
    content: str
    sources_json: str | None = None
    metadata_json: str | None = None
    created_at: datetime

    model_config = {"from_attributes": True}


class ConflictItem(BaseModel):
    statement_a: str
    source_a: str
    statement_b: str
    source_b: str
    severity: str
    explanation: str


class ConflictAnalysisResponse(BaseModel):
    conflicts: list[ConflictItem]
    confidence_assessment: str
    summary: str


class ExecutiveSummaryResponse(BaseModel):
    executive_summary: str
    key_findings: list[str]
    strategic_recommendations: list[str]
    risks: list[str]
    source_documents: list[str]


class HealthResponse(BaseModel):
    status: str
    openai_configured: bool


class UploadResult(BaseModel):
    uploaded: list[DocumentResponse]
    errors: list[dict[str, Any]]
