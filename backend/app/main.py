"""FastAPI application entry point for the Breast Cancer Analyzer.

Initializes the application, loads AI models on startup, and
mounts all API route groups.
"""

from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from loguru import logger

from backend.app.core.config import settings
from backend.app.db.database import init_db
from backend.app.api.routes import auth, analysis, admin


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application startup and shutdown events."""
    logger.info("Starting Breast Cancer Analyzer API...")

    # Initialize database tables
    await init_db()
    logger.info("Database initialized")

    # Load AI models
    try:
        from backend.app.services.ai.classifier import classifier
        await classifier.load_vit_model()
    except Exception as e:
        logger.warning(f"Classifier load deferred: {e}")

    try:
        from backend.app.services.ai.segmentation import segmenter
        await segmenter.load_model()
    except Exception as e:
        logger.warning(f"Segmenter load deferred: {e}")

    try:
        from backend.app.services.ai.survival import survival_analyzer
        await survival_analyzer.load_models()
    except Exception as e:
        logger.warning(f"Survival analyzer load deferred: {e}")

    try:
        from backend.app.services.ai.llm_service import llm_service
        await llm_service.load_llama()
    except Exception as e:
        logger.warning(f"LLaMA load deferred: {e}")

    try:
        from backend.app.services.mlops.tracker import experiment_tracker
        await experiment_tracker.initialize()
    except Exception as e:
        logger.warning(f"MLflow tracker deferred: {e}")

    # Prometheus metrics
    try:
        from prometheus_fastapi_instrumentator import Instrumentator
        Instrumentator().instrument(app).expose(app, endpoint="/metrics")
        logger.info("Prometheus metrics enabled at /metrics")
    except ImportError:
        logger.info("Prometheus instrumentator not installed, metrics disabled")

    logger.info("Breast Cancer Analyzer API ready")
    yield
    logger.info("Shutting down Breast Cancer Analyzer API")


app = FastAPI(
    title="Breast Cancer Analyzer API",
    description=(
        "AI-powered breast cancer classification, tumor segmentation, "
        "and survival analysis platform. Integrates LLaMA, Qwen2.5-VL, "
        "SAM2, and statistical survival models."
    ),
    version="1.0.0",
    lifespan=lifespan,
    docs_url="/docs",
    redoc_url="/redoc",
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Restrict in production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# API Routes
app.include_router(auth.router, prefix=settings.API_PREFIX)
app.include_router(analysis.router, prefix=settings.API_PREFIX)
app.include_router(admin.router, prefix=settings.API_PREFIX)

# Serve uploaded files
uploads_path = Path(settings.UPLOAD_DIR)
uploads_path.mkdir(parents=True, exist_ok=True)
app.mount("/api/v1/files", StaticFiles(directory=str(uploads_path)), name="files")


@app.get("/")
async def root():
    return {
        "name": "Breast Cancer Analyzer API",
        "version": "1.0.0",
        "docs": "/docs",
        "status": "running",
    }


@app.get("/health")
async def health():
    return {"status": "healthy"}
