from typing import List, Optional
from pydantic import BaseModel, Field


class NLPRequest(BaseModel):
    text: str = Field(..., min_length=1)


class VisionRequest(BaseModel):
    image_url: Optional[str] = None
    image_base64: Optional[str] = None


class RecoRequest(BaseModel):
    user_id: Optional[str] = None
    history: Optional[List[str]] = None
    limit: int = 10
