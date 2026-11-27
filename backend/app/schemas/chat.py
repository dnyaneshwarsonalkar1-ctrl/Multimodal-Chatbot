from datetime import datetime
from typing import Optional, List, Dict, Any
from pydantic import BaseModel
from .attachment import AttachmentSchema

class MessageSchema(BaseModel):
    id: str
    conversation_id: str
    role: str
    content: str
    intent_detected: Optional[str] = None
    intent_confidence: Optional[float] = None
    retrieved_context: Optional[str] = None
    citations: Optional[str] = None
    model_used: Optional[str] = None
    feedback: Optional[str] = None
    created_at: datetime
    attachments: Optional[List[AttachmentSchema]] = []

    class Config:
        from_attributes = True

class ChatRequest(BaseModel):
    conversation_id: Optional[str] = None
    message: str
    language: Optional[str] = "en"
    mode: Optional[str] = "concise"  # concise by default; detailed/tutor only when selected
    web_search: Optional[bool] = False
    provider: Optional[str] = "gemini"
    model: Optional[str] = None

class ChatResponse(BaseModel):
    conversation_id: str
    user_message: MessageSchema
    assistant_message: MessageSchema
    pipeline_insights: Dict[str, Any]

class MessageFeedbackRequest(BaseModel):
    message_id: str
    feedback: str  # 'like' or 'dislike' or 'none'
