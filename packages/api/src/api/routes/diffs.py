"""Diff endpoints."""

from datetime import datetime
from uuid import UUID

from fastapi import APIRouter, HTTPException, Query
from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.orm import selectinload

from scraper.database import async_session
from scraper.models import Document, DocumentVersion, DocumentDiff, Company
from scraper.diff import diff_documents

router = APIRouter()


class DiffResponse(BaseModel):
    """Diff response model."""

    id: UUID
    document_id: UUID
    from_version_number: int
    to_version_number: int
    additions_count: int
    deletions_count: int
    modifications_count: int | None = None
    significance_score: float
    created_at: datetime

    class Config:
        from_attributes = True


@router.get("")
async def list_recent_diffs(
    company_slug: str | None = None,
    min_significance: float = Query(0.0, ge=0.0, le=1.0),
    limit: int = Query(50, ge=1, le=100),
):
    """List recent diffs, optionally filtered."""
    async with async_session() as session:
        query = (
            select(DocumentDiff)
            .options(
                selectinload(DocumentDiff.from_version),
                selectinload(DocumentDiff.to_version),
            )
            .where(DocumentDiff.significance_score >= min_significance)
            .order_by(DocumentDiff.created_at.desc())
            .limit(limit)
        )

        if company_slug:
            query = query.join(Document).join(Company).where(Company.slug == company_slug)

        result = await session.execute(query)
        diffs = result.scalars().all()

        return {
            "diffs": [
                DiffResponse(
                    id=d.id,
                    document_id=d.document_id,
                    from_version_number=d.from_version.version_number,
                    to_version_number=d.to_version.version_number,
                    additions_count=d.additions_count,
                    deletions_count=d.deletions_count,
                    significance_score=d.significance_score,
                    created_at=d.created_at,
                )
                for d in diffs
            ],
        }


@router.get("/{diff_id}")
async def get_diff(diff_id: UUID):
    """Get a specific diff with full details."""
    async with async_session() as session:
        result = await session.execute(
            select(DocumentDiff)
            .where(DocumentDiff.id == diff_id)
            .options(
                selectinload(DocumentDiff.from_version),
                selectinload(DocumentDiff.to_version),
            )
        )
        diff = result.scalar_one_or_none()

        if not diff:
            raise HTTPException(status_code=404, detail="Diff not found")

        return {
            "id": diff.id,
            "document_id": diff.document_id,
            "from_version": {
                "id": diff.from_version.id,
                "version_number": diff.from_version.version_number,
                "captured_at": diff.from_version.captured_at,
            },
            "to_version": {
                "id": diff.to_version.id,
                "version_number": diff.to_version.version_number,
                "captured_at": diff.to_version.captured_at,
            },
            "diff_text": diff.diff_text,
            "diff_json": diff.diff_json,
            "additions_count": diff.additions_count,
            "deletions_count": diff.deletions_count,
            "changes_summary": diff.changes_summary,
            "significance_score": diff.significance_score,
            "created_at": diff.created_at,
        }


@router.get("/compare/{company_slug}/{document_slug}")
async def compare_versions(
    company_slug: str,
    document_slug: str,
    from_version: int = Query(..., description="From version number"),
    to_version: int = Query(..., description="To version number"),
):
    """Compare two versions of a document."""
    async with async_session() as session:
        # Get document
        doc_result = await session.execute(
            select(Document)
            .join(Company)
            .where(Company.slug == company_slug)
            .where(Document.slug == document_slug)
        )
        document = doc_result.scalar_one_or_none()

        if not document:
            raise HTTPException(status_code=404, detail="Document not found")

        # Get versions
        from_result = await session.execute(
            select(DocumentVersion)
            .where(DocumentVersion.document_id == document.id)
            .where(DocumentVersion.version_number == from_version)
        )
        from_v = from_result.scalar_one_or_none()

        to_result = await session.execute(
            select(DocumentVersion)
            .where(DocumentVersion.document_id == document.id)
            .where(DocumentVersion.version_number == to_version)
        )
        to_v = to_result.scalar_one_or_none()

        if not from_v or not to_v:
            raise HTTPException(status_code=404, detail="Version not found")

        # Check if diff already exists
        diff_result = await session.execute(
            select(DocumentDiff)
            .where(DocumentDiff.from_version_id == from_v.id)
            .where(DocumentDiff.to_version_id == to_v.id)
        )
        existing_diff = diff_result.scalar_one_or_none()

        if existing_diff:
            return {
                "id": existing_diff.id,
                "diff_text": existing_diff.diff_text,
                "diff_json": existing_diff.diff_json,
                "additions_count": existing_diff.additions_count,
                "deletions_count": existing_diff.deletions_count,
                "significance_score": existing_diff.significance_score,
            }

        # Generate diff on the fly
        diff = diff_documents(
            from_v.content_text,
            to_v.content_text,
            str(from_v.id),
            str(to_v.id),
        )

        return {
            "from_version": {
                "version_number": from_v.version_number,
                "captured_at": from_v.captured_at,
            },
            "to_version": {
                "version_number": to_v.version_number,
                "captured_at": to_v.captured_at,
            },
            "diff_text": diff.unified_diff,
            "diff_json": diff.to_json(),
            "additions_count": diff.additions_count,
            "deletions_count": diff.deletions_count,
            "modifications_count": diff.modifications_count,
            "significance_score": diff.significance_score,
        }
