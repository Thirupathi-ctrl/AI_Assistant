"""Executive summary generation."""

import json

from ai.embeddings import get_openai_client
from ai.prompts import EXECUTIVE_SUMMARY_PROMPT, build_prompt
from ai.retriever import RetrievedChunk, get_vector_store, truncate_text
from backend.config import get_settings
from backend.schemas import ExecutiveSummaryResponse


def _format_chunks(chunks: list[RetrievedChunk]) -> str:
    settings = get_settings()
    lines: list[str] = []
    for chunk in chunks:
        page_info = f", Page {chunk.page_number}" if chunk.page_number else ""
        content = truncate_text(chunk.content, settings.max_chunk_chars)
        lines.append(f"--- {chunk.document_name}{page_info} ---\n{content}\n")
    context = "\n".join(lines)
    return truncate_text(context, settings.max_context_chars)


def generate_executive_summary(user_id: int) -> ExecutiveSummaryResponse:
    settings = get_settings()
    store = get_vector_store()
    chunks = store.get_diverse_user_chunks(user_id, limit=settings.analysis_chunk_limit)

    if not chunks:
        return ExecutiveSummaryResponse(
            executive_summary="No documents have been indexed yet. Upload enterprise documents to generate an executive summary.",
            key_findings=[],
            strategic_recommendations=["Upload strategic initiative documents.", "Index documents before generating insights."],
            risks=[],
            source_documents=[],
        )

    context = _format_chunks(chunks)
    client = get_openai_client()
    response = client.chat.completions.create(
        model=settings.openai_model,
        messages=[
            {"role": "system", "content": "You create executive summaries from enterprise documents. Return JSON only."},
            {"role": "user", "content": build_prompt(EXECUTIVE_SUMMARY_PROMPT, context=context)},
        ],
        temperature=0.3,
        response_format={"type": "json_object"},
    )

    content = response.choices[0].message.content or "{}"
    try:
        data = json.loads(content)
    except json.JSONDecodeError:
        data = {
            "executive_summary": content,
            "key_findings": [],
            "strategic_recommendations": [],
            "risks": [],
            "source_documents": [],
        }

    return ExecutiveSummaryResponse(
        executive_summary=data.get("executive_summary", ""),
        key_findings=data.get("key_findings", []),
        strategic_recommendations=data.get("strategic_recommendations", []),
        risks=data.get("risks", []),
        source_documents=data.get("source_documents", []),
    )
