from datetime import datetime
from typing import Optional, List
from pydantic import BaseModel
from .chat import MessageSchema
from .attachment import AttachmentSchema

class ConversationSchema(BaseModel):
    id: str
    title: str
    created_at: datetime
    updated_at: datetime
    messages: List[MessageSchema] = []
    attachments: Optional[List[AttachmentSchema]] = []

    class Config:
        from_attributes = True

class ConversationSummarySchema(BaseModel):
    id: str
    title: str
    created_at: datetime
    updated_at: datetime
    message_count: int = 0
    has_images: bool = False

    class Config:
        from_attributes = True

class CreateConversationRequest(BaseModel):
    title: Optional[str] = "New Conversation"

class UpdateConversationRequest(BaseModel):
    title: Optional[str] = None
