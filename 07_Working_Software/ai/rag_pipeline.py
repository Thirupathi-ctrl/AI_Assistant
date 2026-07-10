"""RAG pipeline orchestration."""

import json
import re

from ai.embeddings import get_openai_client
from ai.prompts import (
    INSUFFICIENT_INFO_MESSAGE,
    INSUFFICIENT_INFO_RECOMMENDATIONS,
    RAG_SYSTEM_PROMPT,
    RAG_USER_PROMPT,
    build_prompt,
)
from ai.retriever import RetrievedChunk, get_vector_store, truncate_text
from backend.config import get_settings
from backend.schemas import ChatQueryResponse, SourceItem

_INSUFFICIENT_PATTERNS = (
    "do not have enough",
    "don't have enough",
    "does not have enough",
    "doesn't have enough",
    "not enough information",
    "no information",
    "cannot answer",
    "can't answer",
    "unable to answer",
    "unable to determine",
    "not in the context",
    "not found in",
    "no relevant",
    "insufficient information",
    "i don't know",
    "i do not know",
)


def _format_context(chunks: list[RetrievedChunk]) -> str:
    settings = get_settings()
    lines: list[str] = []
    for i, chunk in enumerate(chunks, start=1):
        page_info = f", Page {chunk.page_number}" if chunk.page_number else ""
        content = truncate_text(chunk.content, settings.max_chunk_chars)
        lines.append(
            f"[Source {i}] Document: {chunk.document_name}{page_info}\n"
            f"Relevance: {chunk.relevance_score:.2%}\n"
            f"{content}\n"
        )
    context = "\n".join(lines)
    return truncate_text(context, settings.max_context_chars)


def _build_sources(chunks: list[RetrievedChunk], source_refs: list[int]) -> list[SourceItem]:
    sources: list[SourceItem] = []
    for ref in source_refs:
        idx = ref - 1
        if 0 <= idx < len(chunks):
            chunk = chunks[idx]
            sources.append(
                SourceItem(
                    document_id=chunk.document_id,
                    document_name=chunk.document_name,
                    page=chunk.page_number,
                    excerpt=chunk.content[:400],
                    relevance_score=chunk.relevance_score,
                )
            )
    if not sources and chunks:
        for chunk in chunks[:3]:
            sources.append(
                SourceItem(
                    document_id=chunk.document_id,
                    document_name=chunk.document_name,
                    page=chunk.page_number,
                    excerpt=chunk.content[:400],
                    relevance_score=chunk.relevance_score,
                )
            )
    return sources


def _is_insufficient_answer(answer: str) -> bool:
    normalized = re.sub(r"\s+", " ", answer.strip().lower())
    return any(pattern in normalized for pattern in _INSUFFICIENT_PATTERNS)


def _insufficient_response() -> ChatQueryResponse:
    return ChatQueryResponse(
        answer=INSUFFICIENT_INFO_MESSAGE,
        confidence="low",
        sources=[],
        related_topics=[],
        recommendations=list(INSUFFICIENT_INFO_RECOMMENDATIONS),
    )


def answer_question(user_id: int, question: str) -> ChatQueryResponse:
    settings = get_settings()
    store = get_vector_store()
    chunks = store.query(user_id, question)

    if not chunks:
        return _insufficient_response()

    context = _format_context(chunks)
    client = get_openai_client()
    response = client.chat.completions.create(
        model=settings.openai_model,
        messages=[
            {"role": "system", "content": RAG_SYSTEM_PROMPT},
            {"role": "user", "content": build_prompt(RAG_USER_PROMPT, question=question, context=context)},
        ],
        temperature=0.2,
        response_format={"type": "json_object"},
    )

    content = response.choices[0].message.content or "{}"
    try:
        data = json.loads(content)
    except json.JSONDecodeError:
        data = {
            "answer": content,
            "confidence": "medium",
            "source_refs": list(range(1, min(4, len(chunks) + 1))),
            "related_topics": [],
            "recommendations": [],
        }

    answer = data.get("answer", INSUFFICIENT_INFO_MESSAGE)
    confidence = data.get("confidence", "medium")

    if _is_insufficient_answer(answer):
        return _insufficient_response()

    source_refs = data.get("source_refs", [])
    if not isinstance(source_refs, list):
        source_refs = []

    return ChatQueryResponse(
        answer=answer,
        confidence=confidence,
        sources=_build_sources(chunks, source_refs),
        related_topics=data.get("related_topics", []),
        recommendations=data.get("recommendations", []),
    )
