from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel
from app.database import get_db
from app.models.budget import ChatMessage
from app.models.user import User
from app.routers.auth import get_current_user
from app.services.rag import chat_with_rag

router = APIRouter(prefix="/chat", tags=["chat"])


class MessageRequest(BaseModel):
    content: str


@router.post("/message")
def send_message(
    body: MessageRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    if not body.content.strip():
        raise HTTPException(status_code=400, detail="Message cannot be empty")

    # Load history for context
    history = db.query(ChatMessage).filter(
        ChatMessage.user_id == current_user.id
    ).order_by(ChatMessage.created_at.desc()).limit(10).all()
    history_dicts = [{"role": m.role, "content": m.content} for m in reversed(history)]

    # Save user message
    user_msg = ChatMessage(user_id=current_user.id, role="user", content=body.content)
    db.add(user_msg)
    db.flush()

    # Get AI response via RAG
    answer = chat_with_rag(body.content, current_user.id, db, history_dicts)

    # Save assistant message
    ai_msg = ChatMessage(user_id=current_user.id, role="assistant", content=answer)
    db.add(ai_msg)
    db.commit()

    return {"role": "assistant", "content": answer}


@router.get("/history")
def get_history(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    messages = db.query(ChatMessage).filter(
        ChatMessage.user_id == current_user.id
    ).order_by(ChatMessage.created_at.asc()).all()
    return [{"role": m.role, "content": m.content, "created_at": str(m.created_at)} for m in messages]


@router.delete("/history", status_code=204)
def clear_history(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    db.query(ChatMessage).filter(ChatMessage.user_id == current_user.id).delete()
    db.commit()
