"""
ProposalFlow AI — FastAPI Application Entry Point

Sets up the application with:
- CORS middleware
- Lifespan context manager for startup/shutdown tasks
- All API routers under a versioned prefix
- Health-check and root endpoints
"""

import logging
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import settings

logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan: startup and shutdown tasks.

    On startup:
        - Creates data directories (uploads, generated, FAISS index).
    """
    # ---- Startup ----
    directories = [
        Path(settings.UPLOAD_DIR),
        Path(settings.GENERATED_DIR),
        Path(settings.FAISS_INDEX_PATH),
    ]
    for directory in directories:
        directory.mkdir(parents=True, exist_ok=True)
        logger.info("Ensured directory exists: %s", directory)

    logger.info("ProposalFlow AI v1.0.0 started — environment=%s", settings.ENVIRONMENT)
    yield
    # ---- Shutdown ----
    logger.info("ProposalFlow AI shutting down.")


app = FastAPI(
    title="ProposalFlow AI",
    version="1.0.0",
    description="Multi-agent AI business assistant for proposal generation, "
                "quotation pricing, email drafting, and CRM management.",
    lifespan=lifespan,
)

# ---- CORS Middleware ----
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ---- Register Routers ----
from app.routers import (  # noqa: E402
    analytics,
    auth,
    chat,
    clients,
    documents,
    emails,
    projects,
    proposals,
    quotations,
)

app.include_router(auth.router, prefix=settings.API_V1_PREFIX)
app.include_router(clients.router, prefix=settings.API_V1_PREFIX)
app.include_router(projects.router, prefix=settings.API_V1_PREFIX)
app.include_router(proposals.router, prefix=settings.API_V1_PREFIX)
app.include_router(quotations.router, prefix=settings.API_V1_PREFIX)
app.include_router(emails.router, prefix=settings.API_V1_PREFIX)
app.include_router(documents.router, prefix=settings.API_V1_PREFIX)
app.include_router(chat.router, prefix=settings.API_V1_PREFIX)
app.include_router(analytics.router, prefix=settings.API_V1_PREFIX)


# ---- Root & Health Endpoints ----


@app.get("/", tags=["Root"])
async def root() -> dict:
    """Application root — returns basic info."""
    return {
        "app": settings.APP_NAME,
        "version": "1.0.0",
        "environment": settings.ENVIRONMENT,
        "docs": "/docs",
        "api_prefix": settings.API_V1_PREFIX,
    }


@app.get("/health", tags=["Health"])
async def health_check() -> dict:
    """Health check endpoint for load balancers and monitoring."""
    return {
        "status": "healthy",
        "app": settings.APP_NAME,
        "version": "1.0.0",
    }
