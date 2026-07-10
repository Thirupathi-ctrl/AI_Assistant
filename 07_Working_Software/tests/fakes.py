"""In-memory vector store fake for functional tests."""

from __future__ import annotations

import uuid

from ai.retriever import RetrievedChunk


class InMemoryVectorStore:
    def __init__(self) -> None:
        self._chunks: list[dict] = []

    def add_chunks(self, user_id: int, chunks: list[dict]) -> list[str]:
        ids: list[str] = []
        for chunk in chunks:
            chroma_id = chunk.get("chroma_id") or str(uuid.uuid4())
            ids.append(chroma_id)
            self._chunks.append(
                {
                    "chroma_id": chroma_id,
                    "content": chunk["content"],
                    "document_id": chunk["document_id"],
                    "document_name": chunk["document_name"],
                    "page_number": chunk.get("page_number"),
                    "chunk_index": chunk["chunk_index"],
                    "user_id": user_id,
                }
            )
        return ids

    def delete_document_chunks(self, user_id: int, document_id: int) -> None:
        self._chunks = [
            chunk
            for chunk in self._chunks
            if not (chunk["user_id"] == user_id and chunk["document_id"] == document_id)
        ]

    def _to_retrieved(self, chunk: dict, relevance_score: float = 1.0) -> RetrievedChunk:
        return RetrievedChunk(
            chroma_id=chunk["chroma_id"],
            content=chunk["content"],
            document_id=chunk["document_id"],
            document_name=chunk["document_name"],
            page_number=chunk["page_number"],
            chunk_index=chunk["chunk_index"],
            relevance_score=relevance_score,
        )

    def query(self, user_id: int, question: str, top_k: int | None = None) -> list[RetrievedChunk]:
        del question  # Semantic ranking is mocked in tests.
        k = top_k or 8
        user_chunks = [chunk for chunk in self._chunks if chunk["user_id"] == user_id]
        return [self._to_retrieved(chunk, relevance_score=0.95) for chunk in user_chunks[:k]]

    def get_all_user_chunks(self, user_id: int, limit: int = 30) -> list[RetrievedChunk]:
        return self.get_diverse_user_chunks(user_id, limit=limit)

    def get_diverse_user_chunks(self, user_id: int, limit: int = 30) -> list[RetrievedChunk]:
        user_chunks = [chunk for chunk in self._chunks if chunk["user_id"] == user_id]
        return [self._to_retrieved(chunk) for chunk in user_chunks[:limit]]
