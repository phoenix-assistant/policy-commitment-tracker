"""Celery tasks for scheduled scraping."""

import asyncio
from datetime import datetime, timedelta

from celery import Celery
from celery.schedules import crontab

from .config import settings

# Create Celery app
celery_app = Celery(
    "policy_tracker",
    broker=settings.redis_url,
    backend=settings.redis_url,
)

celery_app.conf.update(
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone="UTC",
    enable_utc=True,
    task_track_started=True,
    task_acks_late=True,
    worker_prefetch_multiplier=1,
)


def run_async(coro):
    """Run async function in sync context."""
    loop = asyncio.new_event_loop()
    try:
        return loop.run_until_complete(coro)
    finally:
        loop.close()


@celery_app.task(bind=True, max_retries=3)
def scrape_document_task(self, document_id: str, url: str):
    """Scrape a single document."""
    from .database import (
        async_session,
        create_diff,
        create_document_version,
        get_alerts_for_document,
        get_latest_version,
    )
    from .diff import diff_documents
    from .scraper import DocumentScraper
    from .alerts import send_change_alerts
    import structlog

    logger = structlog.get_logger()

    async def _scrape():
        async with DocumentScraper() as scraper:
            result = await scraper.scrape_document(url)

        async with async_session() as session:
            from uuid import UUID

            doc_uuid = UUID(document_id)

            # Get document with company
            from sqlalchemy import select
            from .models import Document

            doc_result = await session.execute(
                select(Document).where(Document.id == doc_uuid)
            )
            document = doc_result.scalar_one()

            # Get latest version
            latest = await get_latest_version(session, doc_uuid)

            # Create new version if changed
            new_version = await create_document_version(
                session=session,
                document_id=doc_uuid,
                content_text=result["text"],
                content_hash=result["content_hash"],
                content_html=result["html"],
                source="scrape",
                source_url=result["metadata"]["final_url"],
                captured_at=result["scraped_at"],
                metadata=result["metadata"],
            )

            if new_version and latest:
                # Content changed - create diff
                diff_result = diff_documents(
                    latest.content_text,
                    new_version.content_text,
                    str(latest.id),
                    str(new_version.id),
                )

                await create_diff(
                    session=session,
                    document_id=doc_uuid,
                    from_version_id=latest.id,
                    to_version_id=new_version.id,
                    diff_text=diff_result.unified_diff,
                    diff_json=diff_result.to_json(),
                    additions_count=diff_result.additions_count,
                    deletions_count=diff_result.deletions_count,
                    significance_score=diff_result.significance_score,
                )

                # Send alerts
                alerts = await get_alerts_for_document(
                    session, doc_uuid, document.company_id
                )
                if alerts:
                    alert_data = [
                        {
                            "email": a.email,
                            "webhook_url": a.webhook_url,
                            "min_significance": a.min_significance,
                        }
                        for a in alerts
                    ]

                    from sqlalchemy import select as sa_select
                    from .models import Company

                    company_result = await session.execute(
                        sa_select(Company).where(Company.id == document.company_id)
                    )
                    company = company_result.scalar_one()

                    await send_change_alerts(
                        alert_data,
                        company.name,
                        document.name,
                        document.url,
                        diff_result,
                    )

                logger.info(
                    "document_changed",
                    document_id=document_id,
                    version=new_version.version_number,
                    significance=diff_result.significance_score,
                )
            elif new_version:
                logger.info(
                    "first_version_created",
                    document_id=document_id,
                )
            else:
                logger.info(
                    "document_unchanged",
                    document_id=document_id,
                )

            await session.commit()

    try:
        run_async(_scrape())
    except Exception as e:
        logger.error("scrape_task_failed", document_id=document_id, error=str(e))
        raise self.retry(exc=e, countdown=60 * (self.request.retries + 1))


@celery_app.task
def scrape_all_documents():
    """Scrape all active documents."""
    from .database import async_session, get_documents_to_scrape
    import structlog

    logger = structlog.get_logger()

    async def _get_documents():
        async with async_session() as session:
            documents = await get_documents_to_scrape(session)
            return [(str(d.id), d.url) for d in documents]

    documents = run_async(_get_documents())
    logger.info("scheduling_scrapes", count=len(documents))

    for doc_id, url in documents:
        scrape_document_task.delay(doc_id, url)


@celery_app.task
def import_wayback_history_task(document_id: str, url: str, from_date: str = "20200101"):
    """Import historical versions from Wayback Machine."""
    from .database import async_session, create_document_version
    from .wayback import import_wayback_history
    import structlog

    logger = structlog.get_logger()

    async def _import():
        versions = await import_wayback_history(url, from_date=from_date)

        async with async_session() as session:
            from uuid import UUID

            doc_uuid = UUID(document_id)
            created = 0

            for v in versions:
                result = await create_document_version(
                    session=session,
                    document_id=doc_uuid,
                    content_text=v["text"],
                    content_hash=v["content_hash"],
                    content_html=v["html"],
                    source="wayback",
                    source_url=url,
                    wayback_timestamp=v["wayback_timestamp"],
                    captured_at=v["captured_at"],
                    metadata=v["metadata"],
                )
                if result:
                    created += 1

            await session.commit()
            logger.info(
                "wayback_import_complete",
                document_id=document_id,
                total_versions=len(versions),
                new_versions=created,
            )

    run_async(_import())


# Celery beat schedule
celery_app.conf.beat_schedule = {
    "scrape-all-documents-every-6-hours": {
        "task": "scraper.tasks.scrape_all_documents",
        "schedule": crontab(minute=0, hour="*/6"),
    },
}
