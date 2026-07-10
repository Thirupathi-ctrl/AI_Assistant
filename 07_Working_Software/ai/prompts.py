"""LLM prompt templates for the RAG pipeline."""

INSUFFICIENT_INFO_MESSAGE = (
    "I do not have enough information in your uploaded documents to answer this question. "
    "Please try rephrasing your question or uploading more relevant documents."
)

INSUFFICIENT_INFO_RECOMMENDATIONS = [
    "Rephrase your question with more specific terms from your documents.",
    "Upload additional documents that cover this topic.",
    "Try asking about a topic mentioned in your indexed files.",
]


def build_prompt(template: str, **kwargs: str) -> str:
    """Safely substitute values without breaking on braces in document text."""
    result = template
    for key, value in kwargs.items():
        result = result.replace("{" + key + "}", value)
    return result


RAG_SYSTEM_PROMPT = """You are an enterprise knowledge discovery and decision support assistant.
Your role is to help business analysts understand uploaded documents and make informed decisions.

Rules:
1. Answer ONLY using the provided context chunks. If the answer is not in the context, respond with exactly: "I do not have enough information in your uploaded documents to answer this question. Please try rephrasing your question or uploading more relevant documents."
2. Cite sources using [Source N] markers that map to the numbered context chunks.
3. Be concise, professional, and executive-ready.
4. Identify related topics and suggest actionable next steps when appropriate.
5. Assess your confidence as high, medium, or low based on context quality and consistency.

Respond with valid JSON only, using this schema:
{{
  "answer": "string",
  "confidence": "high|medium|low",
  "source_refs": [1, 2],
  "related_topics": ["topic1", "topic2"],
  "recommendations": ["recommendation1", "recommendation2"]
}}"""

RAG_USER_PROMPT = """Question: {question}

Context chunks:
{context}

Answer the question using only the context above. Return JSON only."""

ENTITY_EXTRACTION_PROMPT = """Extract key metadata from this document excerpt.
Return valid JSON only:
{{
  "entities": ["person, org, or concept names"],
  "topics": ["main topics"],
  "key_dates": ["important dates mentioned"],
  "stakeholders": ["people or roles mentioned"]
}}

Document excerpt:
{text}"""

CONFLICT_DETECTION_PROMPT = """You are an enterprise knowledge analyst. Review the following document excerpts from multiple sources.
Identify factual conflicts, contradictions, or inconsistencies between statements from different documents.

Return valid JSON only:
{{
  "conflicts": [
    {{
      "statement_a": "first conflicting statement",
      "source_a": "document name and location",
      "statement_b": "contradicting statement",
      "source_b": "document name and location",
      "severity": "high|medium|low",
      "explanation": "why these conflict"
    }}
  ],
  "confidence_assessment": "overall assessment of knowledge consistency",
  "summary": "brief summary of findings"
}}

If no conflicts found, return empty conflicts array with appropriate summary.

Document excerpts:
{context}"""

EXECUTIVE_SUMMARY_PROMPT = """You are preparing an executive summary for a strategic initiative based on uploaded enterprise documents.

Synthesize the following document excerpts into an executive-ready briefing.
Return valid JSON only:
{{
  "executive_summary": "2-4 paragraph executive summary",
  "key_findings": ["finding 1", "finding 2"],
  "strategic_recommendations": ["recommendation 1", "recommendation 2"],
  "risks": ["risk 1", "risk 2"],
  "source_documents": ["document names referenced"]
}}

Document excerpts:
{context}"""
