"""Entity and topic extraction via LLM."""

import json

from ai.embeddings import get_openai_client
from ai.prompts import ENTITY_EXTRACTION_PROMPT, build_prompt
from backend.config import get_settings


def extract_metadata(text: str) -> dict:
    settings = get_settings()
    if not settings.openai_api_key or not text.strip():
        return {"entities": [], "topics": [], "key_dates": [], "stakeholders": []}

    excerpt = text[:6000]
    client = get_openai_client()
    response = client.chat.completions.create(
        model=settings.openai_model,
        messages=[
            {"role": "system", "content": "You extract structured metadata. Return JSON only."},
            {"role": "user", "content": build_prompt(ENTITY_EXTRACTION_PROMPT, text=excerpt)},
        ],
        temperature=0.1,
        response_format={"type": "json_object"},
    )
    content = response.choices[0].message.content or "{}"
    try:
        return json.loads(content)
    except json.JSONDecodeError:
        return {"entities": [], "topics": [], "key_dates": [], "stakeholders": []}
