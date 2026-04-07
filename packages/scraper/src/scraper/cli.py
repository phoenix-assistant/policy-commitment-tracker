"""CLI for scraper operations."""

import asyncio
import sys
from datetime import datetime

import click
import structlog

from .config import settings
from .database import (
    async_session,
    create_document_version,
    get_or_create_company,
    get_or_create_document,
    init_db,
)
from .scraper import DocumentScraper
from .sources import DOCUMENT_SOURCES, get_all_documents
from .wayback import import_wayback_history

structlog.configure(
    processors=[
        structlog.processors.TimeStamper(fmt="iso"),
        structlog.dev.ConsoleRenderer(),
    ]
)
logger = structlog.get_logger()


def run_async(coro):
    """Run async function."""
    return asyncio.run(coro)


@click.group()
def cli():
    """Policy Commitment Tracker - Scraper CLI."""
    pass


@cli.command()
def init():
    """Initialize database tables."""

    async def _init():
        await init_db()
        logger.info("database_initialized")

    run_async(_init())


@cli.command()
def seed():
    """Seed database with companies and documents."""

    async def _seed():
        await init_db()

        async with async_session() as session:
            for company_slug, company_data in DOCUMENT_SOURCES.items():
                company = await get_or_create_company(
                    session,
                    name=company_data["name"],
                    slug=company_slug,
                    website=company_data["website"],
                    logo_url=company_data.get("logo_url"),
                )
                logger.info("company_created", name=company.name, slug=company_slug)

                for doc in company_data["documents"]:
                    document = await get_or_create_document(
                        session,
                        company_id=company.id,
                        name=doc["name"],
                        slug=doc["slug"],
                        url=doc["url"],
                        document_type=doc["type"].value,
                    )
                    logger.info(
                        "document_created",
                        company=company_slug,
                        document=doc["name"],
                        url=doc["url"],
                    )

            await session.commit()

        logger.info("seeding_complete")

    run_async(_seed())


@cli.command()
@click.option("--company", "-c", help="Company slug to scrape (all if not specified)")
@click.option("--document", "-d", help="Document slug to scrape")
def scrape(company: str | None, document: str | None):
    """Scrape policy documents."""

    async def _scrape():
        documents = get_all_documents()

        if company:
            documents = [d for d in documents if d["company_slug"] == company]
        if document:
            documents = [d for d in documents if d["slug"] == document]

        if not documents:
            logger.error("no_documents_found")
            return

        logger.info("scraping_documents", count=len(documents))

        async with DocumentScraper() as scraper:
            async with async_session() as session:
                for doc in documents:
                    try:
                        # Get company and document from DB
                        company_obj = await get_or_create_company(
                            session,
                            name=doc["company_name"],
                            slug=doc["company_slug"],
                            website=DOCUMENT_SOURCES[doc["company_slug"]]["website"],
                        )

                        document_obj = await get_or_create_document(
                            session,
                            company_id=company_obj.id,
                            name=doc["name"],
                            slug=doc["slug"],
                            url=doc["url"],
                            document_type=doc["type"].value,
                        )

                        # Scrape
                        result = await scraper.scrape_document(doc["url"])

                        # Save version
                        version = await create_document_version(
                            session,
                            document_id=document_obj.id,
                            content_text=result["text"],
                            content_hash=result["content_hash"],
                            content_html=result["html"],
                            source="scrape",
                            source_url=result["metadata"]["final_url"],
                            captured_at=result["scraped_at"],
                            metadata=result["metadata"],
                        )

                        if version:
                            logger.info(
                                "version_saved",
                                company=doc["company_slug"],
                                document=doc["name"],
                                version=version.version_number,
                                text_length=len(result["text"]),
                            )
                        else:
                            logger.info(
                                "document_unchanged",
                                company=doc["company_slug"],
                                document=doc["name"],
                            )

                    except Exception as e:
                        logger.error(
                            "scrape_failed",
                            company=doc["company_slug"],
                            document=doc["name"],
                            error=str(e),
                        )

                await session.commit()

    run_async(_scrape())


@cli.command()
@click.option("--company", "-c", help="Company slug (all if not specified)")
@click.option("--document", "-d", help="Document slug")
@click.option("--from-date", "-f", default="20200101", help="Start date (YYYYMMDD)")
@click.option("--max-versions", "-m", default=50, type=int, help="Max versions per doc")
def wayback(company: str | None, document: str | None, from_date: str, max_versions: int):
    """Import historical versions from Wayback Machine."""

    async def _import():
        documents = get_all_documents()

        if company:
            documents = [d for d in documents if d["company_slug"] == company]
        if document:
            documents = [d for d in documents if d["slug"] == document]

        if not documents:
            logger.error("no_documents_found")
            return

        logger.info("importing_wayback_history", count=len(documents), from_date=from_date)

        async with async_session() as session:
            for doc in documents:
                try:
                    # Get/create company and document
                    company_obj = await get_or_create_company(
                        session,
                        name=doc["company_name"],
                        slug=doc["company_slug"],
                        website=DOCUMENT_SOURCES[doc["company_slug"]]["website"],
                    )

                    document_obj = await get_or_create_document(
                        session,
                        company_id=company_obj.id,
                        name=doc["name"],
                        slug=doc["slug"],
                        url=doc["url"],
                        document_type=doc["type"].value,
                    )

                    # Import from Wayback
                    versions = await import_wayback_history(
                        doc["url"],
                        from_date=from_date,
                        max_versions=max_versions,
                    )

                    created = 0
                    for v in versions:
                        result = await create_document_version(
                            session,
                            document_id=document_obj.id,
                            content_text=v["text"],
                            content_hash=v["content_hash"],
                            content_html=v["html"],
                            source="wayback",
                            source_url=doc["url"],
                            wayback_timestamp=v["wayback_timestamp"],
                            captured_at=v["captured_at"],
                            metadata=v["metadata"],
                        )
                        if result:
                            created += 1

                    logger.info(
                        "wayback_import_complete",
                        company=doc["company_slug"],
                        document=doc["name"],
                        found=len(versions),
                        created=created,
                    )

                except Exception as e:
                    logger.error(
                        "wayback_import_failed",
                        company=doc["company_slug"],
                        document=doc["name"],
                        error=str(e),
                    )

            await session.commit()

    run_async(_import())


@cli.command()
def list_sources():
    """List all tracked documents."""
    docs = get_all_documents()
    for doc in docs:
        click.echo(f"{doc['company_slug']}/{doc['slug']}: {doc['url']}")
    click.echo(f"\nTotal: {len(docs)} documents from {len(DOCUMENT_SOURCES)} companies")


if __name__ == "__main__":
    cli()
