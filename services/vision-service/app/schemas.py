from typing import List, Optional
from pydantic import BaseModel


class PredictRequest(BaseModel):
    image_url: Optional[str] = None
    image_base64: Optional[str] = None


class Prediction(BaseModel):
    label: str
    score: float


class PredictResponse(BaseModel):
    request_id: str
    service_name: str
    model_version: str
    inference_ms: float
    data: List[Prediction]
