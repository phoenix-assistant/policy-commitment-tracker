"""FastAPI application for Policy Commitment Tracker."""

from contextlib import asynccontextmanager
from typing import Any

import structlog
from fastapi import FastAPI, Query, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from scraper.database import async_session, init_db
from scraper.config import settings

from .routes import companies, documents, commitments, diffs, alerts

structlog.configure(
    processors=[
        structlog.processors.TimeStamper(fmt="iso"),
        structlog.dev.ConsoleRenderer(),
    ]
)
logger = structlog.get_logger()


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan events."""
    logger.info("starting_api")
    await init_db()
    yield
    logger.info("shutting_down_api")


app = FastAPI(
    title="Policy Commitment Tracker API",
    description="Track AI company policy commitments and changes over time",
    version="0.1.0",
    lifespan=lifespan,
    docs_url="/docs",
    redoc_url="/redoc",
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(companies.router, prefix="/api/v1/companies", tags=["Companies"])
app.include_router(documents.router, prefix="/api/v1/documents", tags=["Documents"])
app.include_router(commitments.router, prefix="/api/v1/commitments", tags=["Commitments"])
app.include_router(diffs.router, prefix="/api/v1/diffs", tags=["Diffs"])
app.include_router(alerts.router, prefix="/api/v1/alerts", tags=["Alerts"])


@app.get("/")
async def root():
    """API root."""
    return {
        "name": "Policy Commitment Tracker API",
        "version": "0.1.0",
        "docs": "/docs",
        "status": "healthy",
    }


@app.get("/health")
async def health():
    """Health check endpoint."""
    return {"status": "healthy"}


@app.get("/api/v1/stats")
async def stats():
    """Get overall statistics."""
    from sqlalchemy import select, func
    from scraper.models import Company, Document, DocumentVersion, Commitment

    async with async_session() as session:
        companies_count = await session.scalar(select(func.count(Company.id)))
        documents_count = await session.scalar(select(func.count(Document.id)))
        versions_count = await session.scalar(select(func.count(DocumentVersion.id)))
        commitments_count = await session.scalar(select(func.count(Commitment.id)))

    return {
        "companies": companies_count,
        "documents": documents_count,
        "versions": versions_count,
        "commitments": commitments_count,
    }
