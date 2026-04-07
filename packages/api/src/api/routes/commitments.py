"""Commitment endpoints."""

from datetime import datetime
from uuid import UUID

from fastapi import APIRouter, HTTPException, Query
from pydantic import BaseModel
from sqlalchemy import select, func
from sqlalchemy.orm import selectinload

from scraper.database import async_session
from scraper.models import Commitment, Company, Document

router = APIRouter()


class CommitmentResponse(BaseModel):
    """Commitment response model."""

    id: UUID
    text: str
    normalized_text: str
    commitment_type: str
    category: str
    status: str
    confidence_score: float
    deadline: datetime | None
    quantifiable_target: str | None
    company_name: str | None = None
    document_name: str | None = None
    created_at: datetime

    class Config:
        from_attributes = True


@router.get("")
async def list_commitments(
    company_slug: str | None = None,
    category: str | None = None,
    status: str | None = None,
    min_confidence: float = Query(0.0, ge=0.0, le=1.0),
    limit: int = Query(50, ge=1, le=100),
    offset: int = Query(0, ge=0),
):
    """List commitments with filtering."""
    async with async_session() as session:
        query = select(Commitment).where(Commitment.confidence_score >= min_confidence)

        if company_slug:
            query = query.join(Company, Commitment.company_id == Company.id).where(
                Company.slug == company_slug
            )
        if category:
            query = query.where(Commitment.category == category)
        if status:
            query = query.where(Commitment.status == status)

        query = query.order_by(Commitment.created_at.desc()).limit(limit).offset(offset)

        result = await session.execute(query)
        commitments = result.scalars().all()

        # Get company and document names
        commitment_responses = []
        for c in commitments:
            company_result = await session.execute(
                select(Company).where(Company.id == c.company_id)
            )
            company = company_result.scalar_one_or_none()

            doc_result = await session.execute(
                select(Document).where(Document.id == c.document_id)
            )
            document = doc_result.scalar_one_or_none()

            commitment_responses.append(
                CommitmentResponse(
                    id=c.id,
                    text=c.text,
                    normalized_text=c.normalized_text,
                    commitment_type=c.commitment_type,
                    category=c.category,
                    status=c.status,
                    confidence_score=c.confidence_score,
                    deadline=c.deadline,
                    quantifiable_target=c.quantifiable_target,
                    company_name=company.name if company else None,
                    document_name=document.name if document else None,
                    created_at=c.created_at,
                )
            )

        return {"commitments": commitment_responses, "total": len(commitment_responses)}


@router.get("/stats")
async def commitment_stats():
    """Get commitment statistics."""
    async with async_session() as session:
        # By category
        category_result = await session.execute(
            select(Commitment.category, func.count(Commitment.id))
            .group_by(Commitment.category)
        )
        by_category = dict(category_result.all())

        # By status
        status_result = await session.execute(
            select(Commitment.status, func.count(Commitment.id))
            .group_by(Commitment.status)
        )
        by_status = dict(status_result.all())

        # By commitment type
        type_result = await session.execute(
            select(Commitment.commitment_type, func.count(Commitment.id))
            .group_by(Commitment.commitment_type)
        )
        by_type = dict(type_result.all())

        # Total
        total = await session.scalar(select(func.count(Commitment.id)))

        return {
            "total": total,
            "by_category": by_category,
            "by_status": by_status,
            "by_type": by_type,
        }


@router.get("/{commitment_id}")
async def get_commitment(commitment_id: UUID):
    """Get a specific commitment."""
    async with async_session() as session:
        result = await session.execute(
            select(Commitment).where(Commitment.id == commitment_id)
        )
        commitment = result.scalar_one_or_none()

        if not commitment:
            raise HTTPException(status_code=404, detail="Commitment not found")

        # Get related info
        company_result = await session.execute(
            select(Company).where(Company.id == commitment.company_id)
        )
        company = company_result.scalar_one_or_none()

        doc_result = await session.execute(
            select(Document).where(Document.id == commitment.document_id)
        )
        document = doc_result.scalar_one_or_none()

        return {
            "id": commitment.id,
            "text": commitment.text,
            "normalized_text": commitment.normalized_text,
            "commitment_type": commitment.commitment_type,
            "category": commitment.category,
            "status": commitment.status,
            "status_notes": commitment.status_notes,
            "confidence_score": commitment.confidence_score,
            "deadline": commitment.deadline,
            "quantifiable_target": commitment.quantifiable_target,
            "conditions": commitment.conditions,
            "is_verified": commitment.is_verified,
            "company": {"id": company.id, "name": company.name} if company else None,
            "document": {"id": document.id, "name": document.name} if document else None,
            "created_at": commitment.created_at,
            "updated_at": commitment.updated_at,
        }


class UpdateCommitmentStatus(BaseModel):
    """Update commitment status request."""

    status: str
    status_notes: str | None = None


@router.patch("/{commitment_id}/status")
async def update_commitment_status(commitment_id: UUID, update: UpdateCommitmentStatus):
    """Update the status of a commitment."""
    async with async_session() as session:
        result = await session.execute(
            select(Commitment).where(Commitment.id == commitment_id)
        )
        commitment = result.scalar_one_or_none()

        if not commitment:
            raise HTTPException(status_code=404, detail="Commitment not found")

        commitment.status = update.status
        commitment.status_notes = update.status_notes
        commitment.status_updated_at = datetime.utcnow()

        await session.commit()

        return {"id": commitment.id, "status": commitment.status}
