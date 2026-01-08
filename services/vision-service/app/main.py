import hashlib
import json
import time
import uuid

from fastapi import FastAPI, HTTPException, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse, Response
from prometheus_client import CONTENT_TYPE_LATEST, Counter, Histogram, generate_latest

from .cache import cache_get, cache_set, get_cache_client
from .config import settings
from .logging import get_logger, set_request_id
from .model import load_model
from .schemas import PredictRequest, PredictResponse, Prediction
from .utils import load_image_from_base64, load_image_from_url

logger = get_logger("vision")

app = FastAPI(title="vision-service")
model = load_model()

REQUEST_COUNT = Counter(
    "http_requests_total", "Total HTTP requests", ["service", "route", "method", "status"]
)
REQUEST_LATENCY = Histogram(
    "http_request_duration_seconds", "HTTP request latency", ["service", "route"]
)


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


@app.post("/predict", response_model=PredictResponse)
async def predict(payload: PredictRequest, request: Request):
    if not payload.image_url and not payload.image_base64:
        raise HTTPException(status_code=422, detail="image_url or image_base64 required")

    start = time.time()
    request_id = request.state.request_id

    cache = get_cache_client()
    cache_input = payload.image_url or payload.image_base64
    cache_key = f"vision:{settings.model_version}:{hashlib.sha256(cache_input.encode()).hexdigest()}"

    cached = cache_get(cache, cache_key)
    if cached:
        data = json.loads(cached)
        inference_ms = (time.time() - start) * 1000
        return PredictResponse(
            request_id=request_id,
            service_name=settings.service_name,
            model_version=settings.model_version,
            inference_ms=inference_ms,
            data=[Prediction(**item) for item in data],
        )

    if payload.image_url:
        image = await load_image_from_url(payload.image_url)
    else:
        image = load_image_from_base64(payload.image_base64)

    predictions = model.predict(image)
    cache_set(cache, cache_key, json.dumps(predictions), settings.cache_ttl_seconds)
    inference_ms = (time.time() - start) * 1000
    return PredictResponse(
        request_id=request_id,
        service_name=settings.service_name,
        model_version=settings.model_version,
        inference_ms=inference_ms,
        data=[Prediction(**item) for item in predictions],
    )


@app.get("/healthz")
def healthz(request: Request):
    payload = base_meta(request)
    payload["status"] = "ok"
    return payload


@app.get("/readyz")
def readyz(request: Request):
    ready = True
    cache_status = "disabled"
    if settings.redis_enabled:
        cache = get_cache_client()
        try:
            cache.ping()
            cache_status = "ok"
        except Exception:
            ready = False
            cache_status = "error"
    payload = base_meta(request)
    payload.update(
        {
            "status": "ready" if ready else "not-ready",
            "redis": cache_status,
            "model_loaded": not settings.skip_model_load,
        }
    )
    return payload


@app.get("/metrics")
def metrics():
    return Response(generate_latest(), media_type=CONTENT_TYPE_LATEST)
