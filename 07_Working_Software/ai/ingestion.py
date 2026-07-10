"""Document indexing service — parse, chunk, embed, and store."""

import json
import uuid
from pathlib import Path

from sqlalchemy.orm import Session

from ai.chunker import split_text
from ai.document_processor import get_file_extension, parse_document, SUPPORTED_EXTENSIONS
from ai.entity_extractor import extract_metadata
from ai.retriever import get_vector_store
from ai.embeddings import get_openai_client
from database.models import Chunk, Document


def clear_document_index(db: Session, document: Document) -> None:
    get_vector_store().delete_document_chunks(document.user_id, document.id)
    db.query(Chunk).filter(Chunk.document_id == document.id).delete()
    db.commit()


def process_document(db: Session, document: Document) -> None:
    try:
        get_openai_client()

        if not Path(document.file_path).exists():
            document.status = "failed"
            document.error_message = "Original file not found on disk. Please re-upload the document."
            db.commit()
            return

        segments = parse_document(document.file_path, document.file_type)
        if not segments:
            document.status = "failed"
            document.error_message = "No text could be extracted from this document."
            db.commit()
            return

        all_chunks = []
        page_count = 0
        full_text_parts: list[str] = []

        for segment in segments:
            if segment.page_number:
                page_count = max(page_count, segment.page_number)
            full_text_parts.append(segment.text)
            all_chunks.extend(
                split_text(
                    text=segment.text,
                    document_id=document.id,
                    document_name=document.filename,
                    user_id=document.user_id,
                    page_number=segment.page_number,
                )
            )

        if not all_chunks:
            document.status = "failed"
            document.error_message = "Document contained no indexable text."
            db.commit()
            return

        metadata = extract_metadata("\n\n".join(full_text_parts)[:12000])
        document.metadata_json = json.dumps(metadata)
        document.page_count = page_count or len(segments)

        vector_store = get_vector_store()
        chroma_payload = []
        db_chunks: list[Chunk] = []

        for chunk in all_chunks:
            chroma_id = str(uuid.uuid4())
            chroma_payload.append(
                {
                    "chroma_id": chroma_id,
                    "content": chunk.content,
                    "document_id": chunk.document_id,
                    "document_name": chunk.document_name,
                    "page_number": chunk.page_number,
                    "chunk_index": chunk.chunk_index,
                }
            )
            db_chunks.append(
                Chunk(
                    document_id=document.id,
                    chunk_index=chunk.chunk_index,
                    content=chunk.content,
                    page_number=chunk.page_number,
                    chroma_id=chroma_id,
                )
            )

        vector_store.add_chunks(document.user_id, chroma_payload)
        db.add_all(db_chunks)
        document.status = "indexed"
        document.error_message = None
        db.commit()

    except Exception as exc:
        document.status = "failed"
        document.error_message = str(exc)
        db.commit()


def reindex_document(db: Session, document: Document) -> None:
    document.status = "processing"
    document.error_message = None
    db.commit()
    clear_document_index(db, document)
    process_document(db, document)


def save_uploaded_file(upload_dir: str, user_id: int, document_id: int, filename: str, content: bytes) -> str:
    dest_dir = Path(upload_dir) / str(user_id) / str(document_id)
    dest_dir.mkdir(parents=True, exist_ok=True)
    dest_path = dest_dir / filename
    dest_path.write_bytes(content)
    return str(dest_path)


def is_supported_file(filename: str) -> bool:
    return get_file_extension(filename) in SUPPORTED_EXTENSIONS
