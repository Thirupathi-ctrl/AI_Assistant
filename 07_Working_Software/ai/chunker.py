"""Text chunking utilities."""

from dataclasses import dataclass

from backend.config import get_settings


@dataclass
class TextChunk:
    content: str
    chunk_index: int
    page_number: int | None
    document_id: int
    document_name: str
    user_id: int


def split_text(
    text: str,
    document_id: int,
    document_name: str,
    user_id: int,
    page_number: int | None = None,
) -> list[TextChunk]:
    settings = get_settings()
    chunk_size = settings.chunk_size
    overlap = settings.chunk_overlap

    if not text.strip():
        return []

    chunks: list[TextChunk] = []
    start = 0
    index = 0
    text_len = len(text)

    while start < text_len:
        end = min(start + chunk_size, text_len)
        if end < text_len:
            split_at = text.rfind(" ", start, end)
            if split_at > start + chunk_size // 2:
                end = split_at
        piece = text[start:end].strip()
        if piece:
            chunks.append(
                TextChunk(
                    content=piece,
                    chunk_index=index,
                    page_number=page_number,
                    document_id=document_id,
                    document_name=document_name,
                    user_id=user_id,
                )
            )
            index += 1
        if end >= text_len:
            break
        start = max(end - overlap, start + 1)

    return chunks
