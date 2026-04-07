"""Alert subscription endpoints."""

from uuid import UUID

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, EmailStr
from sqlalchemy import select

from scraper.database import async_session
from scraper.models import Alert, Company, Document

router = APIRouter()


class CreateAlertRequest(BaseModel):
    """Create alert subscription request."""

    email: EmailStr | None = None
    webhook_url: str | None = None
    company_slug: str | None = None
    document_slug: str | None = None
    min_significance: float = 0.0


class AlertResponse(BaseModel):
    """Alert response model."""

    id: UUID
    email: str | None
    webhook_url: str | None
    company_id: UUID | None
    document_id: UUID | None
    min_significance: float
    is_active: bool

    class Config:
        from_attributes = True


@router.post("", response_model=AlertResponse)
async def create_alert(request: CreateAlertRequest):
    """Create a new alert subscription."""
    if not request.email and not request.webhook_url:
        raise HTTPException(
            status_code=400, detail="Either email or webhook_url is required"
        )

    async with async_session() as session:
        company_id = None
        document_id = None

        if request.company_slug:
            result = await session.execute(
                select(Company).where(Company.slug == request.company_slug)
            )
            company = result.scalar_one_or_none()
            if not company:
                raise HTTPException(status_code=404, detail="Company not found")
            company_id = company.id

        if request.document_slug and request.company_slug:
            result = await session.execute(
                select(Document)
                .join(Company)
                .where(Company.slug == request.company_slug)
                .where(Document.slug == request.document_slug)
            )
            document = result.scalar_one_or_none()
            if not document:
                raise HTTPException(status_code=404, detail="Document not found")
            document_id = document.id

        alert = Alert(
            email=request.email,
            webhook_url=request.webhook_url,
            company_id=company_id,
            document_id=document_id,
            min_significance=request.min_significance,
        )
        session.add(alert)
        await session.commit()
        await session.refresh(alert)

        return AlertResponse(
            id=alert.id,
            email=alert.email,
            webhook_url=alert.webhook_url,
            company_id=alert.company_id,
            document_id=alert.document_id,
            min_significance=alert.min_significance,
            is_active=alert.is_active,
        )


@router.get("")
async def list_alerts(email: str | None = None):
    """List alert subscriptions."""
    async with async_session() as session:
        query = select(Alert).where(Alert.is_active == True)
        if email:
            query = query.where(Alert.email == email)

        result = await session.execute(query)
        alerts = result.scalars().all()

        return {
            "alerts": [
                AlertResponse(
                    id=a.id,
                    email=a.email,
                    webhook_url=a.webhook_url,
                    company_id=a.company_id,
                    document_id=a.document_id,
                    min_significance=a.min_significance,
                    is_active=a.is_active,
                )
                for a in alerts
            ]
        }


@router.delete("/{alert_id}")
async def delete_alert(alert_id: UUID):
    """Deactivate an alert subscription."""
    async with async_session() as session:
        result = await session.execute(select(Alert).where(Alert.id == alert_id))
        alert = result.scalar_one_or_none()

        if not alert:
            raise HTTPException(status_code=404, detail="Alert not found")

        alert.is_active = False
        await session.commit()

        return {"message": "Alert deactivated", "id": alert_id}
