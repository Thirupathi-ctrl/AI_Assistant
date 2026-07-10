"""Analysis routes — conflict detection and executive summary."""

import json

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from ai.conflict_detector import detect_conflicts
from ai.summarizer import generate_executive_summary
from backend.dependencies import get_current_user
from backend.schemas import ConflictAnalysisResponse, DocumentResponse, ExecutiveSummaryResponse
from database.db import get_db
from database.models import Document, User

router = APIRouter(prefix="/api/analysis", tags=["analysis"])


@router.post("/conflicts", response_model=ConflictAnalysisResponse)
def analyze_conflicts(current_user: User = Depends(get_current_user)):
    try:
        return detect_conflicts(current_user.id)
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)) from exc


@router.post("/executive-summary", response_model=ExecutiveSummaryResponse)
def executive_summary(current_user: User = Depends(get_current_user)):
    try:
        return generate_executive_summary(current_user.id)
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)) from exc


@router.get("/entities")
def get_entities(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    docs = (
        db.query(Document)
        .filter(Document.user_id == current_user.id, Document.status == "indexed")
        .all()
    )

    entities: set[str] = set()
    topics: set[str] = set()
    stakeholders: set[str] = set()

    for doc in docs:
        if not doc.metadata_json:
            continue
        try:
            meta = json.loads(doc.metadata_json)
        except json.JSONDecodeError:
            continue
        entities.update(meta.get("entities", []))
        topics.update(meta.get("topics", []))
        stakeholders.update(meta.get("stakeholders", []))

    return {
        "entities": sorted(entities),
        "topics": sorted(topics),
        "stakeholders": sorted(stakeholders),
        "documents": [DocumentResponse.model_validate(d) for d in docs],
    }
