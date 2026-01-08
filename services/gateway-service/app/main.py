import os
import time
import uuid
from typing import Any, Dict, Optional

import httpx
from fastapi import Depends, FastAPI, HTTPException, Request, Security
from fastapi.responses import JSONResponse, Response
from fastapi.security.api_key import APIKeyHeader
from pydantic import BaseModel, Field
from prometheus_client import CONTENT_TYPE_LATEST, Counter, Histogram, generate_latest

# -----------------------------
# Config (ENV)
# -----------------------------
SERVICE_NAME = "gateway-service"
MODEL_VERSION = os.getenv("MODEL_VERSION", "1.0.0")
LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")

API_KEY = os.getenv("API_KEY", "devkey")

NLP_SERVICE_URL = os.getenv("NLP_SERVICE_URL", "http://nlp-service:8000")
VISION_SERVICE_URL = os.getenv("VISION_SERVICE_URL", "http://vision-service:8000")
RECO_SERVICE_URL = os.getenv("RECO_SERVICE_URL", "http://reco-service:8000")

TIMEOUT_SECONDS = float(os.getenv("HTTP_TIMEOUT_SECONDS", "10"))

# -----------------------------
# Prometheus Metrics
# -----------------------------
HTTP_REQUESTS_TOTAL = Counter(
    "http_requests_total",
    "Total HTTP requests",
    ["method", "route", "service", "status"],
)

HTTP_REQUEST_DURATION = Histogram(
    "http_request_duration_seconds",
    "HTTP request latency",
    ["route", "service"],
)

# -----------------------------
# Swagger Auth: API Key header
# This is what makes the "Authorize" button appear.
# -----------------------------
api_key_header = APIKeyHeader(name="x-api-key", auto_error=False)

def require_api_key(api_key: Optional[str] = Security(api_key_header)) -> str:
    if not api_key or api_key != API_KEY:
        raise HTTPException(status_code=401, detail="Invalid API key")
    return api_key

# -----------------------------
# Request/Response Schemas
# -----------------------------
class NLPRequest(BaseModel):
    text: str = Field(..., min_length=1)

class VisionRequest(BaseModel):
    # Many vision services accept image_url, base64, etc.
    # Keep generic so your current service can handle.
    image_url: Optional[str] = None
    image_base64: Optional[str] = None

class RecoRequest(BaseModel):
    user_id: Optional[str] = None
    context: Optional[Dict[str, Any]] = None

# -----------------------------
# App
# -----------------------------
app = FastAPI(
    title="gateway-service",
    version="0.1.0",
    description="API Gateway that forwards requests to NLP/Vision/Reco services with API-key auth.",
)

# -----------------------------
# Middleware: attach request_id + measure latency + metrics
# -----------------------------
@app.middleware("http")
async def add_request_id_and_metrics(request: Request, call_next):
    request_id = request.headers.get("x-request-id") or str(uuid.uuid4())
    start = time.time()

    # Run request
    try:
        response = await call_next(request)
        status_code = response.status_code
    except Exception:
        status_code = 500
        raise
    finally:
        duration = time.time() - start
        route = request.url.path
        HTTP_REQUESTS_TOTAL.labels(
            method=request.method, route=route, service=SERVICE_NAME, status=str(status_code)
        ).inc()
        HTTP_REQUEST_DURATION.labels(route=route, service=SERVICE_NAME).observe(duration)

    # Add request id header
    response.headers["x-request-id"] = request_id
    return response

def ok_response(request_id: str, data: Any = None, inference_ms: float = 0.0):
    payload = {
        "request_id": request_id,
        "service_name": SERVICE_NAME,
        "model_version": MODEL_VERSION,
        "inference_ms": inference_ms,
        "status": "ok",
    }
    if data is not None:
        payload["data"] = data
    return payload

def error_response(request_id: str, code: int, message: str):
    payload = {
        "request_id": request_id,
        "service_name": SERVICE_NAME,
        "model_version": MODEL_VERSION,
        "inference_ms": 0,
        "error": {"code": code, "message": message},
    }
    return JSONResponse(status_code=code, content=payload)

# -----------------------------
# Health/Ready/Metrics
# -----------------------------
@app.get("/healthz")
def healthz(request: Request):
    rid = request.headers.get("x-request-id") or str(uuid.uuid4())
    return ok_response(rid, inference_ms=0.0)

@app.get("/readyz")
async def readyz(request: Request):
    """
    Check downstream services are reachable (basic readiness).
    """
    rid = request.headers.get("x-request-id") or str(uuid.uuid4())
    t0 = time.time()
    try:
        async with httpx.AsyncClient(timeout=TIMEOUT_SECONDS) as client:
            # Assuming downstream services expose /healthz (common in your logs)
            r1 = await client.get(f"{NLP_SERVICE_URL}/healthz")
            r2 = await client.get(f"{VISION_SERVICE_URL}/healthz")
            r3 = await client.get(f"{RECO_SERVICE_URL}/healthz")

        ok = (r1.status_code == 200 and r2.status_code == 200 and r3.status_code == 200)
        if not ok:
            return error_response(rid, 503, "One or more downstream services not ready")

        return ok_response(rid, data={"downstream": "ok"}, inference_ms=(time.time() - t0) * 1000)
    except Exception as e:
        return error_response(rid, 503, f"Readiness check failed: {type(e).__name__}")

@app.get("/metrics")
def metrics():
    return Response(generate_latest(), media_type=CONTENT_TYPE_LATEST)

# -----------------------------
# Helper: forward to service
# -----------------------------
async def forward_json(url: str, payload: dict, request: Request) -> JSONResponse:
    rid = request.headers.get("x-request-id") or str(uuid.uuid4())
    t0 = time.time()

    try:
        async with httpx.AsyncClient(timeout=TIMEOUT_SECONDS) as client:
            resp = await client.post(url, json=payload, headers={"x-request-id": rid})
        inference_ms = (time.time() - t0) * 1000

        # Pass-through success
        if 200 <= resp.status_code < 300:
            # If downstream already returns the standard envelope, keep it.
            # Otherwise wrap it.
            try:
                data = resp.json()
                return JSONResponse(status_code=resp.status_code, content=data)
            except Exception:
                return JSONResponse(status_code=resp.status_code, content=ok_response(rid, data=resp.text, inference_ms=inference_ms))

        # Error from downstream
        try:
            err = resp.json()
            return JSONResponse(status_code=resp.status_code, content=err)
        except Exception:
            return error_response(rid, resp.status_code, f"Downstream error: {resp.text}")

    except httpx.TimeoutException:
        return error_response(rid, 504, "Downstream timeout")
    except Exception as e:
        return error_response(rid, 502, f"Gateway error: {type(e).__name__}")

# -----------------------------
# Protected endpoints (API key required)
# These will show "Authorize" in Swagger now.
# -----------------------------
@app.post("/nlp/predict", dependencies=[Depends(require_api_key)])
async def nlp_predict(req: NLPRequest, request: Request):
    return await forward_json(f"{NLP_SERVICE_URL}/predict", req.model_dump(), request)

@app.post("/vision/predict", dependencies=[Depends(require_api_key)])
async def vision_predict(req: VisionRequest, request: Request):
    return await forward_json(f"{VISION_SERVICE_URL}/predict", req.model_dump(), request)

@app.post("/reco/recommend", dependencies=[Depends(require_api_key)])
async def reco_recommend(req: RecoRequest, request: Request):
    return await forward_json(f"{RECO_SERVICE_URL}/recommend", req.model_dump(), request)
