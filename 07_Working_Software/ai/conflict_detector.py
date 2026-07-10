"""Cross-document conflict detection."""

import json

from ai.embeddings import get_openai_client
from ai.prompts import CONFLICT_DETECTION_PROMPT, build_prompt
from ai.retriever import RetrievedChunk, get_vector_store, truncate_text
from backend.config import get_settings
from backend.schemas import ConflictAnalysisResponse, ConflictItem


def _format_chunks(chunks: list[RetrievedChunk]) -> str:
    settings = get_settings()
    lines: list[str] = []
    for chunk in chunks:
        page_info = f", Page {chunk.page_number}" if chunk.page_number else ""
        content = truncate_text(chunk.content, settings.max_chunk_chars)
        lines.append(f"--- {chunk.document_name}{page_info} ---\n{content}\n")
    context = "\n".join(lines)
    return truncate_text(context, settings.max_context_chars)


def detect_conflicts(user_id: int) -> ConflictAnalysisResponse:
    settings = get_settings()
    store = get_vector_store()
    chunks = store.get_diverse_user_chunks(user_id, limit=settings.analysis_chunk_limit)

    if not chunks:
        return ConflictAnalysisResponse(
            conflicts=[],
            confidence_assessment="No indexed documents available for analysis.",
            summary="Upload and index documents before running conflict detection.",
        )

    context = _format_chunks(chunks)
    client = get_openai_client()
    response = client.chat.completions.create(
        model=settings.openai_model,
        messages=[
            {"role": "system", "content": "You detect factual conflicts in enterprise documents. Return JSON only."},
            {"role": "user", "content": build_prompt(CONFLICT_DETECTION_PROMPT, context=context)},
        ],
        temperature=0.1,
        response_format={"type": "json_object"},
    )

    content = response.choices[0].message.content or "{}"
    try:
        data = json.loads(content)
    except json.JSONDecodeError:
        data = {"conflicts": [], "confidence_assessment": "Analysis incomplete", "summary": content}

    conflicts = [
        ConflictItem(
            statement_a=c.get("statement_a", ""),
            source_a=c.get("source_a", ""),
            statement_b=c.get("statement_b", ""),
            source_b=c.get("source_b", ""),
            severity=c.get("severity", "medium"),
            explanation=c.get("explanation", ""),
        )
        for c in data.get("conflicts", [])
    ]

    return ConflictAnalysisResponse(
        conflicts=conflicts,
        confidence_assessment=data.get("confidence_assessment", ""),
        summary=data.get("summary", ""),
    )
