from typing import List, Optional
from pydantic import BaseModel


class RecommendRequest(BaseModel):
    user_id: Optional[str] = None
    history: Optional[List[str]] = None
    limit: int = 10


class RecommendData(BaseModel):
    user_id: Optional[str]
    recommendations: List[str]


class RecommendResponse(BaseModel):
    request_id: str
    service_name: str
    model_version: str
    inference_ms: float
    data: RecommendData
