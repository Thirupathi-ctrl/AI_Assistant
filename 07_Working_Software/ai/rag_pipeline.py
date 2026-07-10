"""RAG pipeline orchestration."""

import json

from ai.embeddings import get_openai_client
from ai.prompts import RAG_SYSTEM_PROMPT, RAG_USER_PROMPT, build_prompt
from ai.retriever import RetrievedChunk, get_vector_store
from backend.config import get_settings
from backend.schemas import ChatQueryResponse, SourceItem


def _format_context(chunks: list[RetrievedChunk]) -> str:
    lines: list[str] = []
    for i, chunk in enumerate(chunks, start=1):
        page_info = f", Page {chunk.page_number}" if chunk.page_number else ""
        lines.append(
            f"[Source {i}] Document: {chunk.document_name}{page_info}\n"
            f"Relevance: {chunk.relevance_score:.2%}\n"
            f"{chunk.content}\n"
        )
    return "\n".join(lines)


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


def answer_question(user_id: int, question: str) -> ChatQueryResponse:
    settings = get_settings()
    store = get_vector_store()
    chunks = store.query(user_id, question)

    if not chunks:
        return ChatQueryResponse(
            answer="I could not find relevant information in your uploaded documents. Please upload documents related to your question and try again.",
            confidence="low",
            sources=[],
            related_topics=[],
            recommendations=["Upload relevant policy documents, reports, or meeting notes.", "Rephrase your question with more specific terms."],
        )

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

    source_refs = data.get("source_refs", [])
    if not isinstance(source_refs, list):
        source_refs = []

    return ChatQueryResponse(
        answer=data.get("answer", "Unable to generate an answer."),
        confidence=data.get("confidence", "medium"),
        sources=_build_sources(chunks, source_refs),
        related_topics=data.get("related_topics", []),
        recommendations=data.get("recommendations", []),
    )
