from datetime import datetime
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel
from sqlalchemy.orm import Session
from sqlalchemy import func, or_

from ..database.session import get_db
from ..models.conversation import Conversation
from ..models.message import Message
from ..models.attachment import Attachment
from ..schemas.conversation import (
    ConversationSchema,
    ConversationSummarySchema,
    CreateConversationRequest,
    UpdateConversationRequest
)
from ..schemas.chat import MessageSchema
from ..schemas.attachment import AttachmentSchema
from ..utils.title_utils import generate_smart_title, is_generic_title

router = APIRouter(prefix="/api/conversations", tags=["Conversations"])


class CreateMessageRequest(BaseModel):
    role: str
    content: str
    model_used: Optional[str] = None


def _build_summary(conv: Conversation, db: Session) -> ConversationSummarySchema:
    msg_count = db.query(func.count(Message.id)).filter(Message.conversation_id == conv.id).scalar() or 0
    img_count = db.query(func.count(Attachment.id)).filter(Attachment.conversation_id == conv.id).scalar() or 0
    return ConversationSummarySchema(
        id=conv.id,
        title=conv.title,
        created_at=conv.created_at,
        updated_at=conv.updated_at,
        message_count=msg_count,
        has_images=img_count > 0
    )


@router.get("", response_model=List[ConversationSummarySchema])
def list_conversations(db: Session = Depends(get_db)):
    conversations = db.query(Conversation).order_by(Conversation.updated_at.desc()).all()
    summaries = []
    for conv in conversations:
        summary = _build_summary(conv, db)
        # Skip orphaned empty placeholder chats with 0 messages
        if summary.message_count == 0 and is_generic_title(conv.title):
            continue
        summaries.append(summary)
    return summaries


@router.get("/search", response_model=List[ConversationSummarySchema])
def search_conversations(
    q: str = Query("", min_length=0),
    db: Session = Depends(get_db)
):
    """Search conversations by title or message content."""
    keyword = q.strip()
    if not keyword:
        return list_conversations(db)

    pattern = f"%{keyword}%"
    matching_conv_ids = (
        db.query(Message.conversation_id)
        .filter(Message.content.ilike(pattern))
        .distinct()
        .all()
    )
    msg_conv_ids = [row[0] for row in matching_conv_ids]

    conversations = (
        db.query(Conversation)
        .filter(
            or_(
                Conversation.title.ilike(pattern),
                Conversation.id.in_(msg_conv_ids) if msg_conv_ids else False
            )
        )
        .order_by(Conversation.updated_at.desc())
        .all()
    )
    return [_build_summary(conv, db) for conv in conversations]

@router.post("", response_model=ConversationSchema)
def create_conversation(req: CreateConversationRequest, db: Session = Depends(get_db)):
    conv = Conversation(title=req.title or "New Conversation")
    db.add(conv)
    db.commit()
    db.refresh(conv)
    return conv

@router.get("/{conv_id}", response_model=ConversationSchema)
def get_conversation(conv_id: str, db: Session = Depends(get_db)):
    conv = db.query(Conversation).filter(Conversation.id == conv_id).first()
    if not conv:
        raise HTTPException(status_code=404, detail="Conversation not found")

    messages = (
        db.query(Message)
        .filter(Message.conversation_id == conv_id)
        .order_by(Message.created_at.asc())
        .all()
    )

    # Attach URLs to attachments for each message
    for msg in messages:
        for att in msg.attachments:
            att.url = att.storage_path

    conv.messages = messages
    return conv

@router.put("/{conv_id}", response_model=ConversationSummarySchema)
@router.patch("/{conv_id}", response_model=ConversationSummarySchema)
def update_conversation(conv_id: str, req: UpdateConversationRequest, db: Session = Depends(get_db)):
    conv = db.query(Conversation).filter(Conversation.id == conv_id).first()
    if not conv:
        raise HTTPException(status_code=404, detail="Conversation not found")

    if req.title is not None and req.title.strip():
        conv.title = req.title.strip()
        conv.updated_at = datetime.utcnow()

    db.commit()
    db.refresh(conv)
    return _build_summary(conv, db)


@router.post("/{conv_id}/messages", response_model=MessageSchema)
def add_message_to_conversation(conv_id: str, req: CreateMessageRequest, db: Session = Depends(get_db)):
    conv = db.query(Conversation).filter(Conversation.id == conv_id).first()
    if not conv:
        raise HTTPException(status_code=404, detail="Conversation not found")

    role = req.role.strip().lower()
    if role not in ("user", "assistant"):
        raise HTTPException(status_code=400, detail="Role must be 'user' or 'assistant'")

    if role == "user" and is_generic_title(conv.title):
        conv.title = generate_smart_title(req.content)

    msg = Message(
        conversation_id=conv_id,
        role=role,
        content=req.content,
        model_used=req.model_used
    )
    conv.updated_at = datetime.utcnow()
    db.add(msg)
    db.commit()
    db.refresh(msg)
    return msg

@router.delete("/{conv_id}")
def delete_conversation(conv_id: str, db: Session = Depends(get_db)):
    conv = db.query(Conversation).filter(Conversation.id == conv_id).first()
    if not conv:
        raise HTTPException(status_code=404, detail="Conversation not found")

    db.delete(conv)
    db.commit()
    return {"status": "success", "message": f"Conversation {conv_id} deleted."}

@router.delete("")
def clear_all_conversations(db: Session = Depends(get_db)):
    db.query(Attachment).delete()
    db.query(Message).delete()
    db.query(Conversation).delete()
    db.commit()
    return {"status": "success", "message": "All conversations cleared."}

@router.delete("/{conv_id}/messages")
def clear_conversation_messages(conv_id: str, db: Session = Depends(get_db)):
    conv = db.query(Conversation).filter(Conversation.id == conv_id).first()
    if not conv:
        raise HTTPException(status_code=404, detail="Conversation not found")

    db.query(Attachment).filter(Attachment.conversation_id == conv_id).delete()
    db.query(Message).filter(Message.conversation_id == conv_id).delete()
    db.commit()
    return {"status": "success", "message": f"Messages in conversation {conv_id} cleared."}
