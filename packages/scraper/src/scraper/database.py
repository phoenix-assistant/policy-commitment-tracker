"""Database operations for document storage."""

from datetime import datetime
from uuid import UUID

from sqlalchemy import select, update
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from sqlalchemy.orm import selectinload

from .config import settings
from .models import (
    Alert,
    Base,
    Company,
    Document,
    DocumentDiff,
    DocumentVersion,
    Commitment,
)

# Create async engine
engine = create_async_engine(
    settings.database_url,
    echo=False,
    pool_size=5,
    max_overflow=10,
)

# Session factory
async_session = async_sessionmaker(engine, expire_on_commit=False)


async def init_db():
    """Initialize database tables."""
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)


async def get_or_create_company(
    session: AsyncSession,
    name: str,
    slug: str,
    website: str,
    **kwargs,
) -> Company:
    """Get existing company or create new one."""
    result = await session.execute(select(Company).where(Company.slug == slug))
    company = result.scalar_one_or_none()

    if company:
        return company

    company = Company(
        name=name,
        slug=slug,
        website=website,
        **kwargs,
    )
    session.add(company)
    await session.flush()
    return company


async def get_or_create_document(
    session: AsyncSession,
    company_id: UUID,
    name: str,
    slug: str,
    url: str,
    document_type: str,
    **kwargs,
) -> Document:
    """Get existing document or create new one."""
    result = await session.execute(
        select(Document).where(
            Document.company_id == company_id,
            Document.slug == slug,
        )
    )
    document = result.scalar_one_or_none()

    if document:
        return document

    document = Document(
        company_id=company_id,
        name=name,
        slug=slug,
        url=url,
        document_type=document_type,
        **kwargs,
    )
    session.add(document)
    await session.flush()
    return document


async def create_document_version(
    session: AsyncSession,
    document_id: UUID,
    content_text: str,
    content_hash: str,
    source: str,
    captured_at: datetime,
    content_html: str | None = None,
    s3_key: str | None = None,
    source_url: str | None = None,
    wayback_timestamp: str | None = None,
    metadata: dict | None = None,
) -> DocumentVersion | None:
    """Create new document version if content changed."""
    # Check if this hash already exists
    result = await session.execute(
        select(DocumentVersion).where(
            DocumentVersion.document_id == document_id,
            DocumentVersion.content_hash == content_hash,
        )
    )
    existing = result.scalar_one_or_none()

    if existing:
        return None  # Content unchanged

    # Get next version number
    result = await session.execute(
        select(DocumentVersion)
        .where(DocumentVersion.document_id == document_id)
        .order_by(DocumentVersion.version_number.desc())
        .limit(1)
    )
    latest = result.scalar_one_or_none()
    version_number = (latest.version_number + 1) if latest else 1

    version = DocumentVersion(
        document_id=document_id,
        version_number=version_number,
        content_text=content_text,
        content_html=content_html,
        content_hash=content_hash,
        s3_key=s3_key,
        source=source,
        source_url=source_url,
        wayback_timestamp=wayback_timestamp,
        captured_at=captured_at,
        metadata_=metadata or {},
    )
    session.add(version)
    await session.flush()

    # Update document last_changed_at
    await session.execute(
        update(Document)
        .where(Document.id == document_id)
        .values(
            last_scraped_at=datetime.utcnow(),
            last_changed_at=captured_at,
        )
    )

    return version


async def create_diff(
    session: AsyncSession,
    document_id: UUID,
    from_version_id: UUID,
    to_version_id: UUID,
    diff_text: str,
    diff_json: dict,
    additions_count: int,
    deletions_count: int,
    significance_score: float,
    changes_summary: str | None = None,
) -> DocumentDiff:
    """Create diff between two versions."""
    diff = DocumentDiff(
        document_id=document_id,
        from_version_id=from_version_id,
        to_version_id=to_version_id,
        diff_text=diff_text,
        diff_json=diff_json,
        additions_count=additions_count,
        deletions_count=deletions_count,
        changes_summary=changes_summary,
        significance_score=significance_score,
    )
    session.add(diff)
    await session.flush()
    return diff


async def get_latest_version(
    session: AsyncSession,
    document_id: UUID,
) -> DocumentVersion | None:
    """Get the latest version of a document."""
    result = await session.execute(
        select(DocumentVersion)
        .where(DocumentVersion.document_id == document_id)
        .order_by(DocumentVersion.captured_at.desc())
        .limit(1)
    )
    return result.scalar_one_or_none()


async def get_document_versions(
    session: AsyncSession,
    document_id: UUID,
    limit: int = 100,
    offset: int = 0,
) -> list[DocumentVersion]:
    """Get versions of a document."""
    result = await session.execute(
        select(DocumentVersion)
        .where(DocumentVersion.document_id == document_id)
        .order_by(DocumentVersion.captured_at.desc())
        .limit(limit)
        .offset(offset)
    )
    return list(result.scalars().all())


async def get_documents_to_scrape(session: AsyncSession) -> list[Document]:
    """Get documents due for scraping."""
    result = await session.execute(
        select(Document)
        .where(Document.is_active == True)
        .options(selectinload(Document.company))
    )
    return list(result.scalars().all())


async def get_alerts_for_document(
    session: AsyncSession,
    document_id: UUID,
    company_id: UUID,
) -> list[Alert]:
    """Get all active alerts for a document or its company."""
    result = await session.execute(
        select(Alert).where(
            Alert.is_active == True,
            (
                (Alert.document_id == document_id)
                | (Alert.company_id == company_id)
                | ((Alert.document_id == None) & (Alert.company_id == None))
            ),
        )
    )
    return list(result.scalars().all())


async def save_commitment(
    session: AsyncSession,
    document_id: UUID,
    version_id: UUID,
    company_id: UUID,
    text: str,
    normalized_text: str,
    commitment_type: str,
    category: str,
    confidence_score: float,
    deadline: datetime | None = None,
    quantifiable_target: str | None = None,
    conditions: list | None = None,
    metadata: dict | None = None,
) -> Commitment:
    """Save an extracted commitment."""
    commitment = Commitment(
        document_id=document_id,
        version_id=version_id,
        company_id=company_id,
        text=text,
        normalized_text=normalized_text,
        commitment_type=commitment_type,
        category=category,
        confidence_score=confidence_score,
        deadline=deadline,
        quantifiable_target=quantifiable_target,
        conditions=conditions or [],
        metadata_=metadata or {},
    )
    session.add(commitment)
    await session.flush()
    return commitment


async def get_company_commitments(
    session: AsyncSession,
    company_id: UUID,
    status: str | None = None,
    limit: int = 100,
) -> list[Commitment]:
    """Get commitments for a company."""
    query = select(Commitment).where(Commitment.company_id == company_id)
    if status:
        query = query.where(Commitment.status == status)
    query = query.order_by(Commitment.created_at.desc()).limit(limit)

    result = await session.execute(query)
    return list(result.scalars().all())
