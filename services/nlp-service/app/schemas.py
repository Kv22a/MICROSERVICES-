from typing import Dict
from pydantic import BaseModel, Field


class PredictRequest(BaseModel):
    text: str = Field(..., min_length=1)


class SentimentData(BaseModel):
    label: str
    score: float
    scores: Dict[str, float]


class PredictResponse(BaseModel):
    request_id: str
    service_name: str
    model_version: str
    inference_ms: float
    data: SentimentData
