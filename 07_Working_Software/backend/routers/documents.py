"""Document management routes."""

from pathlib import Path

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile, status
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session

from ai.document_processor import get_file_extension
from ai.ingestion import is_supported_file, process_document, reindex_document, save_uploaded_file
from ai.retriever import get_vector_store
from backend.config import get_settings
from backend.dependencies import get_current_user
from backend.schemas import DocumentResponse, UploadResult
from database.db import get_db
from database.models import Document, User

router = APIRouter(prefix="/api/documents", tags=["documents"])


@router.post("/upload", response_model=UploadResult)
async def upload_documents(
    files: list[UploadFile] = File(...),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    settings = get_settings()
    uploaded: list[Document] = []
    errors: list[dict] = []

    if not settings.openai_api_key or settings.openai_api_key.startswith("sk-your-"):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="OPENAI_API_KEY is not configured. Add your key to .env and restart the server.",
        )

    for file in files:
        if not file.filename:
            errors.append({"filename": "unknown", "error": "Missing filename"})
            continue

        if not is_supported_file(file.filename):
            errors.append({
                "filename": file.filename,
                "error": f"Unsupported file type. Supported: PDF, DOCX, XLSX, PPTX, TXT, MD",
            })
            continue

        content = await file.read()
        if not content:
            errors.append({"filename": file.filename, "error": "File is empty"})
            continue

        doc = Document(
            user_id=current_user.id,
            filename=file.filename,
            file_type=get_file_extension(file.filename),
            file_path="",
            status="processing",
        )
        db.add(doc)
        db.commit()
        db.refresh(doc)

        try:
            file_path = save_uploaded_file(settings.upload_dir, current_user.id, doc.id, file.filename, content)
            doc.file_path = file_path
            db.commit()
            process_document(db, doc)
            db.refresh(doc)
            uploaded.append(doc)
        except Exception as exc:
            doc.status = "failed"
            doc.error_message = str(exc)
            db.commit()
            errors.append({"filename": file.filename, "error": str(exc)})

    return UploadResult(uploaded=uploaded, errors=errors)


@router.get("", response_model=list[DocumentResponse])
def list_documents(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    docs = (
        db.query(Document)
        .filter(Document.user_id == current_user.id)
        .order_by(Document.created_at.desc())
        .all()
    )
    return docs


@router.post("/{document_id}/reindex", response_model=DocumentResponse)
def reindex_single_document(
    document_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    doc = (
        db.query(Document)
        .filter(Document.id == document_id, Document.user_id == current_user.id)
        .first()
    )
    if not doc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Document not found")

    settings = get_settings()
    if not settings.openai_api_key or settings.openai_api_key.startswith("sk-your-"):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="OPENAI_API_KEY is not configured. Add your key to .env and restart the server.",
        )

    reindex_document(db, doc)
    db.refresh(doc)
    return doc


@router.get("/{document_id}", response_model=DocumentResponse)
def get_document(
    document_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    doc = (
        db.query(Document)
        .filter(Document.id == document_id, Document.user_id == current_user.id)
        .first()
    )
    if not doc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Document not found")
    return doc


@router.delete("/{document_id}")
def delete_document(
    document_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    doc = (
        db.query(Document)
        .filter(Document.id == document_id, Document.user_id == current_user.id)
        .first()
    )
    if not doc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Document not found")

    get_vector_store().delete_document_chunks(current_user.id, document_id)

    if doc.file_path and Path(doc.file_path).exists():
        Path(doc.file_path).unlink(missing_ok=True)

    db.delete(doc)
    db.commit()
    return {"message": "Document deleted"}


@router.get("/{document_id}/download")
def download_document(
    document_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    doc = (
        db.query(Document)
        .filter(Document.id == document_id, Document.user_id == current_user.id)
        .first()
    )
    if not doc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Document not found")
    if not Path(doc.file_path).exists():
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="File not found on disk")
    return FileResponse(path=doc.file_path, filename=doc.filename)
