import os


class Settings:
    service_name = "vision-service"
    model_version = os.getenv("MODEL_VERSION", "1.0.0")
    redis_enabled = os.getenv("REDIS_ENABLED", "false").lower() == "true"
    redis_url = os.getenv("REDIS_URL", "redis://localhost:6379/0")
    cache_ttl_seconds = int(os.getenv("CACHE_TTL_SECONDS", "300"))
    log_level = os.getenv("LOG_LEVEL", "INFO")
    skip_model_load = os.getenv("SKIP_MODEL_LOAD", "false").lower() == "true"


settings = Settings()
