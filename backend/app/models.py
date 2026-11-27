import uuid
from datetime import datetime
from typing import Optional, List, Any, Dict
from sqlalchemy import Column, String, Text, DateTime, Float, ForeignKey
from sqlalchemy.orm import relationship
from pydantic import BaseModel, Field
from .database import Base

# --- SQLAlchemy Models ---

class Conversation(Base):
    __tablename__ = "conversations"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    title = Column(String(255), nullable=False, default="New Conversation")
    language = Column(String(10), nullable=False, default="en")
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    messages = relationship("Message", back_populates="conversation", cascade="all, delete-orphan", order_by="Message.created_at")
    documents = relationship("UploadedDocument", back_populates="conversation", cascade="all, delete-orphan")

class Message(Base):
    __tablename__ = "messages"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    conversation_id = Column(String(36), ForeignKey("conversations.id", ondelete="CASCADE"), nullable=False)
    role = Column(String(20), nullable=False)  # 'user', 'assistant', 'system'
    content = Column(Text, nullable=False)
    language = Column(String(10), default="en")
    intent_detected = Column(String(100), nullable=True)
    intent_confidence = Column(Float, nullable=True)
    retrieved_context = Column(Text, nullable=True)
    model_used = Column(String(50), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    conversation = relationship("Conversation", back_populates="messages")

class UploadedDocument(Base):
    __tablename__ = "uploaded_documents"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    conversation_id = Column(String(36), ForeignKey("conversations.id", ondelete="CASCADE"), nullable=False)
    filename = Column(String(255), nullable=False)
    file_type = Column(String(50), nullable=False)
    extracted_text = Column(Text, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)

    conversation = relationship("Conversation", back_populates="documents")


# --- Pydantic Schemas ---

class MessageSchema(BaseModel):
    id: str
    conversation_id: str
    role: str
    content: str
    language: Optional[str] = "en"
    intent_detected: Optional[str] = None
    intent_confidence: Optional[float] = None
    retrieved_context: Optional[str] = None
    model_used: Optional[str] = None
    created_at: datetime

    class Config:
        from_attributes = True

class ConversationSchema(BaseModel):
    id: str
    title: str
    language: str
    created_at: datetime
    updated_at: datetime
    messages: List[MessageSchema] = []

    class Config:
        from_attributes = True

class ConversationSummarySchema(BaseModel):
    id: str
    title: str
    language: str
    created_at: datetime
    updated_at: datetime
    message_count: int = 0

    class Config:
        from_attributes = True

class CreateConversationRequest(BaseModel):
    title: Optional[str] = "New Conversation"
    language: Optional[str] = "en"

class UpdateConversationRequest(BaseModel):
    title: Optional[str] = None
    language: Optional[str] = None

class ChatRequest(BaseModel):
    conversation_id: Optional[str] = None
    message: str
    language: Optional[str] = "en"
    mode: Optional[str] = "tutor"  # 'tutor', 'concise', 'coding', 'standard'

class ChatResponse(BaseModel):
    conversation_id: str
    user_message: MessageSchema
    assistant_message: MessageSchema
    pipeline_insights: Dict[str, Any]

class IntentInspectionRequest(BaseModel):
    text: str

class IntentInspectionResponse(BaseModel):
    preprocessed_text: str
    predicted_intent: str
    confidence: float
    top_matches: List[Dict[str, Any]]
    retrieved_knowledge: List[Dict[str, Any]]
    recommended_action: str
