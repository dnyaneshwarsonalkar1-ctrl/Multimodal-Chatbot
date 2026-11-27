import uuid
from datetime import datetime
from sqlalchemy import Column, String, Text, DateTime, Float, ForeignKey
from sqlalchemy.orm import relationship
from ..database.session import Base

class Message(Base):
    __tablename__ = "messages"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    conversation_id = Column(String(36), ForeignKey("conversations.id", ondelete="CASCADE"), nullable=False)
    role = Column(String(20), nullable=False)  # 'user', 'assistant', 'system'
    content = Column(Text, nullable=False)
    intent_detected = Column(String(100), nullable=True)
    intent_confidence = Column(Float, nullable=True)
    retrieved_context = Column(Text, nullable=True)
    citations = Column(Text, nullable=True)  # JSON-encoded web/source citations
    model_used = Column(String(100), nullable=True)
    feedback = Column(String(20), nullable=True)  # 'like', 'dislike', or None
    created_at = Column(DateTime, default=datetime.utcnow)

    conversation = relationship("Conversation", back_populates="messages")
    attachments = relationship("Attachment", back_populates="message", cascade="all, delete-orphan")
