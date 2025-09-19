from pydantic import BaseModel, Field
from typing import List, Optional
from datetime import datetime
import uuid

class ResponseOption(BaseModel):
    type: str
    description: str
    text: str
    category: str = "standard"  # standard, ai_enhanced, assertive

class SituationRequest(BaseModel):
    situation: str = Field(..., min_length=1, max_length=1000)
    user_id: Optional[str] = None
    generate_ai_responses: bool = True

class SituationResponse(BaseModel):
    situation_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    situation: str
    responses: List[ResponseOption]
    created_at: datetime = Field(default_factory=datetime.utcnow)
    user_id: Optional[str] = None

class HistoryResponse(BaseModel):
    history: List[SituationResponse]
    total: int