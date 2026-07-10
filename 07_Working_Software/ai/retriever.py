"""ChromaDB vector store and semantic retrieval."""

import uuid
from dataclasses import dataclass

import chromadb
from chromadb.config import Settings as ChromaSettings

from ai.embeddings import embed_query, embed_texts
from backend.config import get_settings


@dataclass
class RetrievedChunk:
    chroma_id: str
    content: str
    document_id: int
    document_name: str
    page_number: int | None
    chunk_index: int
    relevance_score: float


class VectorStore:
    def __init__(self):
        settings = get_settings()
        self._client = chromadb.PersistentClient(
            path=settings.chroma_persist_dir,
            settings=ChromaSettings(anonymized_telemetry=False),
        )
        self._collection = self._client.get_or_create_collection(
            name="enterprise_knowledge",
            metadata={"hnsw:space": "cosine"},
        )

    def add_chunks(
        self,
        user_id: int,
        chunks: list[dict],
    ) -> list[str]:
        if not chunks:
            return []

        texts = [c["content"] for c in chunks]
        embeddings = embed_texts(texts)
        ids: list[str] = []
        metadatas: list[dict] = []

        for chunk, embedding in zip(chunks, embeddings):
            chroma_id = chunk.get("chroma_id") or str(uuid.uuid4())
            ids.append(chroma_id)
            metadatas.append(
                {
                    "user_id": str(user_id),
                    "document_id": str(chunk["document_id"]),
                    "document_name": chunk["document_name"],
                    "page_number": str(chunk.get("page_number") or 0),
                    "chunk_index": str(chunk["chunk_index"]),
                }
            )

        self._collection.add(
            ids=ids,
            embeddings=embeddings,
            documents=texts,
            metadatas=metadatas,
        )
        return ids

    def delete_document_chunks(self, user_id: int, document_id: int) -> None:
        try:
            self._collection.delete(
                where={"$and": [{"user_id": str(user_id)}, {"document_id": str(document_id)}]}
            )
        except Exception:
            pass

    def query(self, user_id: int, question: str, top_k: int | None = None) -> list[RetrievedChunk]:
        settings = get_settings()
        k = top_k or settings.top_k_results
        query_embedding = embed_query(question)
        results = self._collection.query(
            query_embeddings=[query_embedding],
            n_results=k,
            where={"user_id": str(user_id)},
            include=["documents", "metadatas", "distances"],
        )

        retrieved: list[RetrievedChunk] = []
        if not results["ids"] or not results["ids"][0]:
            return retrieved

        for i, chroma_id in enumerate(results["ids"][0]):
            meta = results["metadatas"][0][i]
            distance = results["distances"][0][i] if results["distances"] else 1.0
            relevance = max(0.0, 1.0 - distance)
            page_raw = meta.get("page_number", "0")
            page_number = int(page_raw) if page_raw and page_raw != "0" else None
            retrieved.append(
                RetrievedChunk(
                    chroma_id=chroma_id,
                    content=results["documents"][0][i],
                    document_id=int(meta["document_id"]),
                    document_name=meta["document_name"],
                    page_number=page_number,
                    chunk_index=int(meta["chunk_index"]),
                    relevance_score=round(relevance, 4),
                )
            )
        return retrieved

    def get_all_user_chunks(self, user_id: int, limit: int = 30) -> list[RetrievedChunk]:
        try:
            results = self._collection.get(
                where={"user_id": str(user_id)},
                include=["documents", "metadatas"],
                limit=limit,
            )
        except Exception:
            return []

        chunks: list[RetrievedChunk] = []
        for i, chroma_id in enumerate(results.get("ids", [])):
            meta = results["metadatas"][i]
            page_raw = meta.get("page_number", "0")
            page_number = int(page_raw) if page_raw and page_raw != "0" else None
            chunks.append(
                RetrievedChunk(
                    chroma_id=chroma_id,
                    content=results["documents"][i],
                    document_id=int(meta["document_id"]),
                    document_name=meta["document_name"],
                    page_number=page_number,
                    chunk_index=int(meta["chunk_index"]),
                    relevance_score=1.0,
                )
            )
        return chunks


_vector_store: VectorStore | None = None


def get_vector_store() -> VectorStore:
    global _vector_store
    if _vector_store is None:
        _vector_store = VectorStore()
    return _vector_store
