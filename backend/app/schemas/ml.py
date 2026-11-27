from typing import List, Dict, Any, Optional
from pydantic import BaseModel

class IntentInspectionRequest(BaseModel):
    text: str

class IntentInspectionResponse(BaseModel):
    preprocessed_text: str
    predicted_intent: str
    confidence: float
    top_matches: List[Dict[str, Any]]
    retrieved_knowledge: List[Dict[str, Any]]
    recommended_action: str
