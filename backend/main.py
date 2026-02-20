import os
from contextlib import asynccontextmanager
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from dotenv import load_dotenv

load_dotenv()

from database import Base, engine
# Import all models so SQLAlchemy picks them up before create_all
from models.product import Product            # noqa: F401
from models.workflow import Workflow          # noqa: F401
from models.agent_conversation import AgentConversation  # noqa: F401
from models.document import Document         # noqa: F401

from routers import products, workflows, documents, analytics, agents


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Create database tables on startup."""
    Base.metadata.create_all(bind=engine)
    print("Database tables created (or already exist).")
    yield
    # Shutdown: nothing special needed for SQLite


app = FastAPI(
    title="Healthcare & Biomedical Product Management API",
    description=(
        "Agentic platform for managing healthcare and biomedical products across the full "
        "development lifecycle — from early research through regulatory approval and commercialisation. "
        "Powered by Claude claude-opus-4-6 AI agents for regulatory, clinical, market, and risk analysis."
    ),
    version="1.0.0",
    lifespan=lifespan,
)

# --- CORS ---
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# --- Routers ---
app.include_router(products.router, prefix="/api")
app.include_router(workflows.router, prefix="/api")
app.include_router(documents.router, prefix="/api")
app.include_router(analytics.router, prefix="/api")
app.include_router(agents.router, prefix="/api")


# --- Root ---
@app.get("/", tags=["Health"])
def root():
    return {
        "app": "Healthcare & Biomedical Product Management API",
        "version": "1.0.0",
        "status": "running",
        "ai_model": "claude-opus-4-6",
        "agents": ["regulatory", "clinical", "market", "risk"],
        "docs": "/docs",
        "redoc": "/redoc",
    }


@app.get("/health", tags=["Health"])
def health_check():
    return {"status": "healthy", "database": "connected"}


# --- Error Handlers ---
@app.exception_handler(404)
async def not_found_handler(request: Request, exc):
    return JSONResponse(
        status_code=404,
        content={"detail": f"Resource not found: {request.url.path}"},
    )


@app.exception_handler(500)
async def internal_error_handler(request: Request, exc):
    return JSONResponse(
        status_code=500,
        content={"detail": "Internal server error. Please check server logs."},
    )


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info",
    )
