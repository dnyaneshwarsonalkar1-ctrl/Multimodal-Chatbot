from datetime import datetime
from typing import Optional
from pydantic import BaseModel

class AttachmentSchema(BaseModel):
    id: str
    conversation_id: str
    message_id: Optional[str] = None
    filename: str
    mime_type: str
    storage_path: str
    url: Optional[str] = None
    file_size: Optional[int] = 0
    created_at: datetime

    class Config:
        from_attributes = True
