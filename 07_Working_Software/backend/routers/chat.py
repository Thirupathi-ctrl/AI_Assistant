"""Chat and Q&A routes."""

import json

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from ai.rag_pipeline import answer_question
from backend.dependencies import get_current_user
from backend.schemas import (
    ChatQueryRequest,
    ChatQueryResponse,
    ChatSessionResponse,
    MessageResponse,
)
from database.db import get_db
from database.models import ChatSession, Message, User

router = APIRouter(prefix="/api/chat", tags=["chat"])


@router.post("/sessions", response_model=ChatSessionResponse, status_code=status.HTTP_201_CREATED)
def create_session(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    session = ChatSession(user_id=current_user.id, title="New Session")
    db.add(session)
    db.commit()
    db.refresh(session)
    return session


@router.get("/sessions", response_model=list[ChatSessionResponse])
def list_sessions(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    sessions = (
        db.query(ChatSession)
        .filter(ChatSession.user_id == current_user.id)
        .order_by(ChatSession.created_at.desc())
        .all()
    )
    return sessions


@router.get("/sessions/{session_id}/messages", response_model=list[MessageResponse])
def get_messages(
    session_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    session = (
        db.query(ChatSession)
        .filter(ChatSession.id == session_id, ChatSession.user_id == current_user.id)
        .first()
    )
    if not session:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Session not found")
    return session.messages


@router.post("/sessions/{session_id}/query", response_model=ChatQueryResponse)
def query_session(
    session_id: int,
    payload: ChatQueryRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    session = (
        db.query(ChatSession)
        .filter(ChatSession.id == session_id, ChatSession.user_id == current_user.id)
        .first()
    )
    if not session:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Session not found")

    user_message = Message(session_id=session.id, role="user", content=payload.question)
    db.add(user_message)

    if session.title == "New Session":
        session.title = payload.question[:80]

    try:
        result = answer_question(current_user.id, payload.question)
    except ValueError as exc:
        db.rollback()
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)) from exc

    assistant_message = Message(
        session_id=session.id,
        role="assistant",
        content=result.answer,
        sources_json=json.dumps([s.model_dump() for s in result.sources]),
        metadata_json=json.dumps({
            "confidence": result.confidence,
            "related_topics": result.related_topics,
            "recommendations": result.recommendations,
        }),
    )
    db.add(assistant_message)
    db.commit()

    return result
