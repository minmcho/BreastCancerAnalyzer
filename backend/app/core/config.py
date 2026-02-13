"""Application configuration loaded from environment variables."""

from pathlib import Path
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env", env_file_encoding="utf-8", extra="ignore"
    )

    # App
    APP_NAME: str = "BreastCancerAnalyzer"
    APP_ENV: str = "development"
    DEBUG: bool = True
    SECRET_KEY: str = "change-me-in-production"
    API_PREFIX: str = "/api/v1"

    # Database
    DATABASE_URL: str = "sqlite+aiosqlite:///./breast_cancer.db"
    DATABASE_URL_SYNC: str = "sqlite:///./breast_cancer.db"

    # Redis
    REDIS_URL: str = "redis://localhost:6379/0"

    # AI Models
    LLAMA_MODEL_PATH: str = "models/weights/llama-3.2-8b-medical.gguf"
    QWEN_MODEL_ID: str = "Qwen/Qwen2.5-VL-7B-Instruct"
    SAM_MODEL_PATH: str = "models/weights/sam2_hiera_large.pt"
    CLASSIFICATION_MODEL_PATH: str = "models/weights/breast_cancer_classifier.pt"

    # HuggingFace
    HF_TOKEN: str = ""
    HF_HOME: str = "models/weights/hf_cache"

    # MLflow
    MLFLOW_TRACKING_URI: str = "http://localhost:5000"
    MLFLOW_EXPERIMENT_NAME: str = "breast_cancer_analyzer"

    # WandB
    WANDB_API_KEY: str = ""
    WANDB_PROJECT: str = "breast-cancer-analyzer"

    # Storage
    UPLOAD_DIR: str = "data/uploads"
    MODEL_DIR: str = "models/weights"
    MAX_UPLOAD_SIZE_MB: int = 100

    # Auth
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    ALGORITHM: str = "HS256"
    ADMIN_EMAIL: str = "admin@breastcancer.ai"
    ADMIN_PASSWORD: str = "changeme"

    # Celery
    CELERY_BROKER_URL: str = "redis://localhost:6379/1"
    CELERY_RESULT_BACKEND: str = "redis://localhost:6379/2"

    @property
    def upload_path(self) -> Path:
        path = Path(self.UPLOAD_DIR)
        path.mkdir(parents=True, exist_ok=True)
        return path

    @property
    def model_path(self) -> Path:
        path = Path(self.MODEL_DIR)
        path.mkdir(parents=True, exist_ok=True)
        return path


settings = Settings()
