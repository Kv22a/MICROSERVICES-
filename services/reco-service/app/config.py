import os


class Settings:
    service_name = "reco-service"
    model_version = os.getenv("MODEL_VERSION", "1.0.0")
    db_path = os.getenv("RECO_DB_PATH", "./data/reco.db")
    log_level = os.getenv("LOG_LEVEL", "INFO")


settings = Settings()
