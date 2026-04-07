"""Document scraper with content extraction."""

import asyncio
import hashlib
from datetime import datetime
from typing import Any

import httpx
import structlog
from bs4 import BeautifulSoup
from tenacity import retry, stop_after_attempt, wait_exponential
from trafilatura import extract

from .config import settings

logger = structlog.get_logger()


class ScraperError(Exception):
    """Base scraper error."""

    pass


class DocumentScraper:
    """Scraper for policy documents."""

    def __init__(self):
        self.client: httpx.AsyncClient | None = None

    async def __aenter__(self):
        self.client = httpx.AsyncClient(
            timeout=settings.request_timeout,
            headers={
                "User-Agent": settings.user_agent,
                "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
                "Accept-Language": "en-US,en;q=0.5",
            },
            follow_redirects=True,
        )
        return self

    async def __aexit__(self, *args):
        if self.client:
            await self.client.aclose()

    @retry(stop=stop_after_attempt(3), wait=wait_exponential(min=1, max=10))
    async def fetch_url(self, url: str) -> tuple[str, dict[str, Any]]:
        """Fetch URL content and metadata."""
        if not self.client:
            raise ScraperError("Scraper not initialized. Use async context manager.")

        logger.info("fetching_url", url=url)
        response = await self.client.get(url)
        response.raise_for_status()

        metadata = {
            "status_code": response.status_code,
            "content_type": response.headers.get("content-type", ""),
            "content_length": len(response.content),
            "final_url": str(response.url),
            "fetched_at": datetime.utcnow().isoformat(),
        }

        return response.text, metadata

    def extract_text(self, html: str, url: str) -> str:
        """Extract clean text from HTML using trafilatura."""
        # Try trafilatura first (best for articles)
        text = extract(
            html,
            include_comments=False,
            include_tables=True,
            no_fallback=False,
            favor_precision=True,
            url=url,
        )

        if text and len(text) > 200:
            return text

        # Fallback to BeautifulSoup for simpler pages
        soup = BeautifulSoup(html, "lxml")

        # Remove scripts, styles, nav, footer
        for tag in soup(["script", "style", "nav", "footer", "header", "aside"]):
            tag.decompose()

        # Try common content selectors
        content = None
        selectors = [
            "main",
            "article",
            '[role="main"]',
            ".content",
            "#content",
            ".post-content",
            ".article-content",
        ]

        for selector in selectors:
            found = soup.select_one(selector)
            if found:
                content = found
                break

        if not content:
            content = soup.body or soup

        # Extract text with better spacing
        text = content.get_text(separator="\n", strip=True)

        # Clean up excessive whitespace
        lines = [line.strip() for line in text.split("\n") if line.strip()]
        return "\n\n".join(lines)

    def compute_hash(self, text: str) -> str:
        """Compute SHA-256 hash of content."""
        return hashlib.sha256(text.encode("utf-8")).hexdigest()

    async def scrape_document(self, url: str) -> dict[str, Any]:
        """Scrape a document and return structured result."""
        html, metadata = await self.fetch_url(url)
        text = self.extract_text(html, url)
        content_hash = self.compute_hash(text)

        return {
            "url": url,
            "html": html,
            "text": text,
            "content_hash": content_hash,
            "metadata": metadata,
            "scraped_at": datetime.utcnow(),
        }


async def scrape_documents(urls: list[str]) -> list[dict[str, Any]]:
    """Scrape multiple documents concurrently."""
    async with DocumentScraper() as scraper:
        semaphore = asyncio.Semaphore(settings.max_concurrent_scrapes)

        async def bounded_scrape(url: str) -> dict[str, Any] | None:
            async with semaphore:
                try:
                    return await scraper.scrape_document(url)
                except Exception as e:
                    logger.error("scrape_failed", url=url, error=str(e))
                    return None

        tasks = [bounded_scrape(url) for url in urls]
        results = await asyncio.gather(*tasks)
        return [r for r in results if r is not None]
