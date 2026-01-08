import os


class Settings:
    service_name = "gateway-service"
    api_key = os.getenv("API_KEY", "devkey")
    model_version = os.getenv("MODEL_VERSION", "1.0.0")
    rate_limit_requests = int(os.getenv("RATE_LIMIT_REQUESTS", "60"))
    rate_limit_window_seconds = int(os.getenv("RATE_LIMIT_WINDOW_SECONDS", "60"))
    nlp_service_url = os.getenv("NLP_SERVICE_URL", "http://localhost:8001")
    vision_service_url = os.getenv("VISION_SERVICE_URL", "http://localhost:8002")
    reco_service_url = os.getenv("RECO_SERVICE_URL", "http://localhost:8003")
    log_level = os.getenv("LOG_LEVEL", "INFO")


settings = Settings()
