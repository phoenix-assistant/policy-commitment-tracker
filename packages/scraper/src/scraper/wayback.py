"""Wayback Machine historical import."""

import asyncio
from datetime import datetime
from typing import Any

import httpx
import structlog
from tenacity import retry, stop_after_attempt, wait_exponential

from .config import settings
from .scraper import DocumentScraper

logger = structlog.get_logger()


class WaybackClient:
    """Client for Internet Archive Wayback Machine."""

    CDX_API = "https://web.archive.org/cdx/search/cdx"
    WAYBACK_URL = "https://web.archive.org/web"

    def __init__(self):
        self.client: httpx.AsyncClient | None = None

    async def __aenter__(self):
        self.client = httpx.AsyncClient(
            timeout=60,
            headers={"User-Agent": settings.user_agent},
            follow_redirects=True,
        )
        return self

    async def __aexit__(self, *args):
        if self.client:
            await self.client.aclose()

    @retry(stop=stop_after_attempt(3), wait=wait_exponential(min=2, max=30))
    async def get_snapshots(
        self,
        url: str,
        from_date: str | None = None,
        to_date: str | None = None,
        limit: int | None = None,
    ) -> list[dict[str, str]]:
        """Get list of available snapshots for a URL."""
        if not self.client:
            raise RuntimeError("Client not initialized")

        params = {
            "url": url,
            "output": "json",
            "fl": "timestamp,original,statuscode,mimetype,digest",
            "filter": "statuscode:200",
            "collapse": "digest",  # Dedupe by content hash
        }

        if from_date:
            params["from"] = from_date
        if to_date:
            params["to"] = to_date
        if limit:
            params["limit"] = str(limit)

        logger.info("fetching_wayback_snapshots", url=url)
        response = await self.client.get(self.CDX_API, params=params)
        response.raise_for_status()

        data = response.json()
        if not data or len(data) < 2:
            return []

        # First row is headers
        headers = data[0]
        snapshots = []
        for row in data[1:]:
            snapshot = dict(zip(headers, row))
            snapshot["wayback_url"] = f"{self.WAYBACK_URL}/{snapshot['timestamp']}/{snapshot['original']}"
            snapshots.append(snapshot)

        logger.info("found_snapshots", url=url, count=len(snapshots))
        return snapshots

    async def fetch_snapshot(self, wayback_url: str, timestamp: str) -> tuple[str, dict[str, Any]]:
        """Fetch content from a specific Wayback snapshot."""
        if not self.client:
            raise RuntimeError("Client not initialized")

        # Rate limit
        await asyncio.sleep(settings.wayback_rate_limit_seconds)

        logger.info("fetching_wayback_snapshot", url=wayback_url, timestamp=timestamp)
        response = await self.client.get(wayback_url)
        response.raise_for_status()

        # Parse wayback timestamp to datetime
        captured_at = datetime.strptime(timestamp, "%Y%m%d%H%M%S")

        metadata = {
            "source": "wayback",
            "wayback_timestamp": timestamp,
            "captured_at": captured_at.isoformat(),
            "status_code": response.status_code,
        }

        return response.text, metadata


async def import_wayback_history(
    url: str,
    from_date: str = "20200101",
    to_date: str | None = None,
    max_versions: int = 100,
) -> list[dict[str, Any]]:
    """Import historical versions of a document from Wayback Machine."""
    results = []

    async with WaybackClient() as wayback:
        # Get list of snapshots
        snapshots = await wayback.get_snapshots(
            url,
            from_date=from_date,
            to_date=to_date,
            limit=max_versions,
        )

        if not snapshots:
            logger.warning("no_wayback_snapshots", url=url)
            return []

        # Create scraper for text extraction
        async with DocumentScraper() as scraper:
            for snapshot in snapshots:
                try:
                    html, metadata = await wayback.fetch_snapshot(
                        snapshot["wayback_url"],
                        snapshot["timestamp"],
                    )

                    text = scraper.extract_text(html, url)
                    content_hash = scraper.compute_hash(text)

                    results.append(
                        {
                            "url": url,
                            "html": html,
                            "text": text,
                            "content_hash": content_hash,
                            "metadata": metadata,
                            "wayback_timestamp": snapshot["timestamp"],
                            "captured_at": datetime.strptime(
                                snapshot["timestamp"], "%Y%m%d%H%M%S"
                            ),
                        }
                    )

                    logger.info(
                        "imported_snapshot",
                        url=url,
                        timestamp=snapshot["timestamp"],
                        text_length=len(text),
                    )

                except Exception as e:
                    logger.error(
                        "wayback_fetch_failed",
                        url=url,
                        timestamp=snapshot["timestamp"],
                        error=str(e),
                    )
                    continue

    return results


async def import_all_documents(
    documents: list[dict], from_date: str = "20200101"
) -> dict[str, list[dict[str, Any]]]:
    """Import Wayback history for multiple documents."""
    all_results = {}

    for doc in documents:
        url = doc["url"]
        logger.info("importing_document_history", url=url, company=doc.get("company_slug"))

        results = await import_wayback_history(url, from_date=from_date)
        if results:
            all_results[url] = results

    return all_results
