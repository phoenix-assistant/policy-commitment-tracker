"""Document endpoints."""

from datetime import datetime
from uuid import UUID

from fastapi import APIRouter, HTTPException, Query
from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.orm import selectinload

from scraper.database import async_session, get_document_versions
from scraper.models import Document, DocumentVersion, Company

router = APIRouter()


class VersionResponse(BaseModel):
    """Document version response."""

    id: UUID
    version_number: int
    content_hash: str
    source: str
    captured_at: datetime
    text_preview: str | None = None

    class Config:
        from_attributes = True


class DocumentResponse(BaseModel):
    """Document response model."""

    id: UUID
    name: str
    slug: str
    url: str
    document_type: str
    company_name: str
    company_slug: str
    last_changed_at: datetime | None
    version_count: int = 0

    class Config:
        from_attributes = True


@router.get("")
async def list_documents(
    company_slug: str | None = None,
    document_type: str | None = None,
    limit: int = Query(50, ge=1, le=100),
    offset: int = Query(0, ge=0),
):
    """List documents with optional filtering."""
    async with async_session() as session:
        query = (
            select(Document)
            .options(selectinload(Document.company))
            .options(selectinload(Document.versions))
        )

        if company_slug:
            query = query.join(Company).where(Company.slug == company_slug)
        if document_type:
            query = query.where(Document.document_type == document_type)

        query = query.order_by(Document.name).limit(limit).offset(offset)

        result = await session.execute(query)
        documents = result.scalars().all()

        return {
            "documents": [
                DocumentResponse(
                    id=d.id,
                    name=d.name,
                    slug=d.slug,
                    url=d.url,
                    document_type=d.document_type,
                    company_name=d.company.name,
                    company_slug=d.company.slug,
                    last_changed_at=d.last_changed_at,
                    version_count=len(d.versions),
                )
                for d in documents
            ],
            "total": len(documents),
        }


@router.get("/{company_slug}/{document_slug}")
async def get_document(company_slug: str, document_slug: str):
    """Get a specific document."""
    async with async_session() as session:
        result = await session.execute(
            select(Document)
            .join(Company)
            .where(Company.slug == company_slug)
            .where(Document.slug == document_slug)
            .options(selectinload(Document.company))
        )
        document = result.scalar_one_or_none()

        if not document:
            raise HTTPException(status_code=404, detail="Document not found")

        # Get version count
        versions = await get_document_versions(session, document.id, limit=1000)

        return {
            "id": document.id,
            "name": document.name,
            "slug": document.slug,
            "url": document.url,
            "document_type": document.document_type,
            "company": {
                "id": document.company.id,
                "name": document.company.name,
                "slug": document.company.slug,
            },
            "last_changed_at": document.last_changed_at,
            "version_count": len(versions),
        }


@router.get("/{company_slug}/{document_slug}/versions")
async def get_document_versions_endpoint(
    company_slug: str,
    document_slug: str,
    limit: int = Query(50, ge=1, le=100),
    offset: int = Query(0, ge=0),
):
    """Get all versions of a document."""
    async with async_session() as session:
        # Get document
        result = await session.execute(
            select(Document)
            .join(Company)
            .where(Company.slug == company_slug)
            .where(Document.slug == document_slug)
        )
        document = result.scalar_one_or_none()

        if not document:
            raise HTTPException(status_code=404, detail="Document not found")

        versions = await get_document_versions(session, document.id, limit=limit, offset=offset)

        return {
            "document_id": document.id,
            "document_name": document.name,
            "versions": [
                VersionResponse(
                    id=v.id,
                    version_number=v.version_number,
                    content_hash=v.content_hash,
                    source=v.source,
                    captured_at=v.captured_at,
                    text_preview=v.content_text[:500] if v.content_text else None,
                )
                for v in versions
            ],
        }


@router.get("/{company_slug}/{document_slug}/versions/{version_number}")
async def get_document_version(company_slug: str, document_slug: str, version_number: int):
    """Get a specific version of a document."""
    async with async_session() as session:
        result = await session.execute(
            select(DocumentVersion)
            .join(Document)
            .join(Company)
            .where(Company.slug == company_slug)
            .where(Document.slug == document_slug)
            .where(DocumentVersion.version_number == version_number)
        )
        version = result.scalar_one_or_none()

        if not version:
            raise HTTPException(status_code=404, detail="Version not found")

        return {
            "id": version.id,
            "version_number": version.version_number,
            "content_text": version.content_text,
            "content_hash": version.content_hash,
            "source": version.source,
            "source_url": version.source_url,
            "wayback_timestamp": version.wayback_timestamp,
            "captured_at": version.captured_at,
            "metadata": version.metadata_,
        }


@router.get("/{company_slug}/{document_slug}/latest")
async def get_latest_version(company_slug: str, document_slug: str):
    """Get the latest version of a document."""
    async with async_session() as session:
        result = await session.execute(
            select(Document)
            .join(Company)
            .where(Company.slug == company_slug)
            .where(Document.slug == document_slug)
        )
        document = result.scalar_one_or_none()

        if not document:
            raise HTTPException(status_code=404, detail="Document not found")

        from scraper.database import get_latest_version as db_get_latest

        version = await db_get_latest(session, document.id)

        if not version:
            raise HTTPException(status_code=404, detail="No versions found")

        return {
            "id": version.id,
            "version_number": version.version_number,
            "content_text": version.content_text,
            "content_hash": version.content_hash,
            "source": version.source,
            "captured_at": version.captured_at,
        }
