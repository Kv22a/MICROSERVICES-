import time
import uuid

from fastapi import FastAPI, HTTPException, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse, Response
from prometheus_client import CONTENT_TYPE_LATEST, Counter, Histogram, generate_latest

from .config import settings
from .db import RecoDB
from .logging import get_logger, set_request_id
from .schemas import RecommendData, RecommendRequest, RecommendResponse

logger = get_logger("reco")

app = FastAPI(title="reco-service")

REQUEST_COUNT = Counter(
    "http_requests_total", "Total HTTP requests", ["service", "route", "method", "status"]
)
REQUEST_LATENCY = Histogram(
    "http_request_duration_seconds", "HTTP request latency", ["service", "route"]
)

POPULAR_ITEMS = [
    "item-1",
    "item-2",
    "item-3",
    "item-4",
    "item-5",
    "item-6",
    "item-7",
    "item-8",
    "item-9",
    "item-10",
]

reco_db = RecoDB(settings.db_path)


@app.middleware("http")
async def request_middleware(request: Request, call_next):
    request_id = request.headers.get("X-Request-ID") or str(uuid.uuid4())
    set_request_id(request_id)
    request.state.request_id = request_id
    start = time.time()
    response = None
    status_code = 500
    try:
        response = await call_next(request)
        status_code = response.status_code
        return response
    finally:
        duration = time.time() - start
        route = request.url.path
        REQUEST_COUNT.labels(settings.service_name, route, request.method, str(status_code)).inc()
        REQUEST_LATENCY.labels(settings.service_name, route).observe(duration)
        if response is not None:
            response.headers["X-Request-ID"] = request_id


def base_meta(request: Request, start_time: float | None = None):
    inference_ms = (time.time() - start_time) * 1000 if start_time else 0.0
    return {
        "request_id": request.state.request_id,
        "service_name": settings.service_name,
        "model_version": settings.model_version,
        "inference_ms": inference_ms,
    }


def error_payload(request: Request, code: int, message: str):
    payload = base_meta(request)
    payload["error"] = {"code": code, "message": message}
    return payload


@app.exception_handler(HTTPException)
async def http_exception_handler(request: Request, exc: HTTPException):
    return JSONResponse(
        status_code=exc.status_code,
        content=error_payload(request, exc.status_code, str(exc.detail)),
    )


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    return JSONResponse(
        status_code=422,
        content=error_payload(request, 422, "Validation failed"),
    )


@app.exception_handler(Exception)
async def unhandled_exception_handler(request: Request, exc: Exception):
    logger.error(f"Unhandled error: {exc}")
    return JSONResponse(
        status_code=500,
        content=error_payload(request, 500, "Internal server error"),
    )


@app.post("/recommend", response_model=RecommendResponse)
def recommend(payload: RecommendRequest, request: Request):
    start = time.time()
    request_id = request.state.request_id
    seen = set()
    if payload.user_id:
        if payload.history:
            reco_db.add_history(payload.user_id, payload.history)
        seen = reco_db.get_history(payload.user_id)

    recommendations = [item for item in POPULAR_ITEMS if item not in seen]
    if len(recommendations) < payload.limit:
        recommendations = (recommendations + POPULAR_ITEMS)[: payload.limit]
    else:
        recommendations = recommendations[: payload.limit]

    inference_ms = (time.time() - start) * 1000
    return RecommendResponse(
        request_id=request_id,
        service_name=settings.service_name,
        model_version=settings.model_version,
        inference_ms=inference_ms,
        data=RecommendData(user_id=payload.user_id, recommendations=recommendations),
    )


@app.get("/healthz")
def healthz(request: Request):
    payload = base_meta(request)
    payload["status"] = "ok"
    return payload


@app.get("/readyz")
def readyz(request: Request):
    status = "ready"
    try:
        reco_db.get_history("_readyz")
    except Exception:
        status = "not-ready"
    payload = base_meta(request)
    payload["status"] = status
    return payload


@app.get("/metrics")
def metrics():
    return Response(generate_latest(), media_type=CONTENT_TYPE_LATEST)
