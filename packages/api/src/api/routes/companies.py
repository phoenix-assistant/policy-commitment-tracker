"""Company endpoints."""

from uuid import UUID

from fastapi import APIRouter, HTTPException, Query
from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.orm import selectinload

from scraper.database import async_session
from scraper.models import Company, Document

router = APIRouter()


class CompanyResponse(BaseModel):
    """Company response model."""

    id: UUID
    name: str
    slug: str
    website: str
    description: str | None
    logo_url: str | None
    document_count: int = 0

    class Config:
        from_attributes = True


class CompanyListResponse(BaseModel):
    """List of companies response."""

    companies: list[CompanyResponse]
    total: int


@router.get("", response_model=CompanyListResponse)
async def list_companies(
    limit: int = Query(50, ge=1, le=100),
    offset: int = Query(0, ge=0),
):
    """List all tracked companies."""
    async with async_session() as session:
        # Get companies with document count
        result = await session.execute(
            select(Company)
            .options(selectinload(Company.documents))
            .order_by(Company.name)
            .limit(limit)
            .offset(offset)
        )
        companies = result.scalars().all()

        total_result = await session.execute(select(Company))
        total = len(total_result.scalars().all())

        return CompanyListResponse(
            companies=[
                CompanyResponse(
                    id=c.id,
                    name=c.name,
                    slug=c.slug,
                    website=c.website,
                    description=c.description,
                    logo_url=c.logo_url,
                    document_count=len(c.documents),
                )
                for c in companies
            ],
            total=total,
        )


@router.get("/{slug}", response_model=CompanyResponse)
async def get_company(slug: str):
    """Get a company by slug."""
    async with async_session() as session:
        result = await session.execute(
            select(Company)
            .where(Company.slug == slug)
            .options(selectinload(Company.documents))
        )
        company = result.scalar_one_or_none()

        if not company:
            raise HTTPException(status_code=404, detail="Company not found")

        return CompanyResponse(
            id=company.id,
            name=company.name,
            slug=company.slug,
            website=company.website,
            description=company.description,
            logo_url=company.logo_url,
            document_count=len(company.documents),
        )


@router.get("/{slug}/documents")
async def get_company_documents(slug: str):
    """Get all documents for a company."""
    async with async_session() as session:
        result = await session.execute(
            select(Company)
            .where(Company.slug == slug)
            .options(selectinload(Company.documents))
        )
        company = result.scalar_one_or_none()

        if not company:
            raise HTTPException(status_code=404, detail="Company not found")

        return {
            "company": {
                "id": company.id,
                "name": company.name,
                "slug": company.slug,
            },
            "documents": [
                {
                    "id": d.id,
                    "name": d.name,
                    "slug": d.slug,
                    "url": d.url,
                    "document_type": d.document_type,
                    "last_changed_at": d.last_changed_at,
                }
                for d in company.documents
            ],
        }
