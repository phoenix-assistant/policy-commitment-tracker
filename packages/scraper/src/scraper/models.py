"""Database models for document storage."""

from datetime import datetime
from enum import Enum
from uuid import UUID, uuid4

from sqlalchemy import (
    JSON,
    DateTime,
    ForeignKey,
    Index,
    String,
    Text,
    UniqueConstraint,
)
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship


class Base(DeclarativeBase):
    """Base model class."""

    pass


class DocumentType(str, Enum):
    """Types of policy documents we track."""

    SAFETY_POLICY = "safety_policy"
    RSP = "rsp"  # Responsible Scaling Policy
    TERMS_OF_SERVICE = "terms_of_service"
    CHARTER = "charter"
    AI_PRINCIPLES = "ai_principles"
    BLOG_POST = "blog_post"
    PRESS_RELEASE = "press_release"
    OTHER = "other"


class ChangeType(str, Enum):
    """Types of changes detected."""

    ADDITION = "addition"
    DELETION = "deletion"
    MODIFICATION = "modification"
    STRUCTURAL = "structural"


class Company(Base):
    """AI company being tracked."""

    __tablename__ = "companies"

    id: Mapped[UUID] = mapped_column(primary_key=True, default=uuid4)
    name: Mapped[str] = mapped_column(String(255), unique=True)
    slug: Mapped[str] = mapped_column(String(255), unique=True, index=True)
    website: Mapped[str] = mapped_column(String(500))
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    logo_url: Mapped[str | None] = mapped_column(String(500), nullable=True)
    metadata_: Mapped[dict] = mapped_column("metadata", JSONB, default=dict)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, default=datetime.utcnow, onupdate=datetime.utcnow
    )

    documents: Mapped[list["Document"]] = relationship(back_populates="company")


class Document(Base):
    """A policy document being tracked."""

    __tablename__ = "documents"

    id: Mapped[UUID] = mapped_column(primary_key=True, default=uuid4)
    company_id: Mapped[UUID] = mapped_column(ForeignKey("companies.id"), index=True)
    name: Mapped[str] = mapped_column(String(500))
    slug: Mapped[str] = mapped_column(String(255), index=True)
    url: Mapped[str] = mapped_column(String(2000))
    document_type: Mapped[DocumentType] = mapped_column(String(50))
    is_active: Mapped[bool] = mapped_column(default=True)
    scrape_frequency_hours: Mapped[int] = mapped_column(default=6)
    last_scraped_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    last_changed_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    metadata_: Mapped[dict] = mapped_column("metadata", JSONB, default=dict)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, default=datetime.utcnow, onupdate=datetime.utcnow
    )

    __table_args__ = (
        UniqueConstraint("company_id", "slug", name="uq_document_company_slug"),
        Index("ix_document_last_scraped", "last_scraped_at"),
    )

    company: Mapped["Company"] = relationship(back_populates="documents")
    versions: Mapped[list["DocumentVersion"]] = relationship(
        back_populates="document", order_by="desc(DocumentVersion.captured_at)"
    )


class DocumentVersion(Base):
    """A specific version/snapshot of a document."""

    __tablename__ = "document_versions"

    id: Mapped[UUID] = mapped_column(primary_key=True, default=uuid4)
    document_id: Mapped[UUID] = mapped_column(ForeignKey("documents.id"), index=True)
    version_number: Mapped[int] = mapped_column()
    content_text: Mapped[str] = mapped_column(Text)  # Cleaned text
    content_html: Mapped[str | None] = mapped_column(Text, nullable=True)  # Raw HTML
    content_hash: Mapped[str] = mapped_column(String(64), index=True)  # SHA-256
    s3_key: Mapped[str | None] = mapped_column(String(500), nullable=True)  # Raw snapshot
    source: Mapped[str] = mapped_column(String(50))  # "scrape", "wayback", "manual"
    source_url: Mapped[str | None] = mapped_column(String(2000), nullable=True)
    wayback_timestamp: Mapped[str | None] = mapped_column(String(14), nullable=True)
    captured_at: Mapped[datetime] = mapped_column(DateTime, index=True)
    metadata_: Mapped[dict] = mapped_column("metadata", JSONB, default=dict)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    __table_args__ = (
        UniqueConstraint("document_id", "content_hash", name="uq_version_hash"),
        Index("ix_version_captured", "document_id", "captured_at"),
    )

    document: Mapped["Document"] = relationship(back_populates="versions")
    diffs_from: Mapped[list["DocumentDiff"]] = relationship(
        foreign_keys="DocumentDiff.from_version_id", back_populates="from_version"
    )
    diffs_to: Mapped[list["DocumentDiff"]] = relationship(
        foreign_keys="DocumentDiff.to_version_id", back_populates="to_version"
    )
    commitments: Mapped[list["Commitment"]] = relationship(back_populates="version")


class DocumentDiff(Base):
    """Diff between two document versions."""

    __tablename__ = "document_diffs"

    id: Mapped[UUID] = mapped_column(primary_key=True, default=uuid4)
    document_id: Mapped[UUID] = mapped_column(ForeignKey("documents.id"), index=True)
    from_version_id: Mapped[UUID] = mapped_column(ForeignKey("document_versions.id"))
    to_version_id: Mapped[UUID] = mapped_column(ForeignKey("document_versions.id"))
    diff_text: Mapped[str] = mapped_column(Text)  # Unified diff format
    diff_json: Mapped[dict] = mapped_column(JSONB)  # Structured diff for UI
    additions_count: Mapped[int] = mapped_column(default=0)
    deletions_count: Mapped[int] = mapped_column(default=0)
    changes_summary: Mapped[str | None] = mapped_column(Text, nullable=True)
    significance_score: Mapped[float] = mapped_column(default=0.0)  # 0-1, ML-scored
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    __table_args__ = (
        UniqueConstraint("from_version_id", "to_version_id", name="uq_diff_versions"),
    )

    from_version: Mapped["DocumentVersion"] = relationship(foreign_keys=[from_version_id])
    to_version: Mapped["DocumentVersion"] = relationship(foreign_keys=[to_version_id])


class Commitment(Base):
    """An extracted commitment/promise from a document."""

    __tablename__ = "commitments"

    id: Mapped[UUID] = mapped_column(primary_key=True, default=uuid4)
    document_id: Mapped[UUID] = mapped_column(ForeignKey("documents.id"), index=True)
    version_id: Mapped[UUID] = mapped_column(ForeignKey("document_versions.id"), index=True)
    company_id: Mapped[UUID] = mapped_column(ForeignKey("companies.id"), index=True)

    text: Mapped[str] = mapped_column(Text)  # The commitment text
    normalized_text: Mapped[str] = mapped_column(Text)  # Cleaned version
    commitment_type: Mapped[str] = mapped_column(String(100))  # "will", "will not", "deadline"
    category: Mapped[str] = mapped_column(String(100))  # "safety", "deployment", "research"

    # Extracted details
    deadline: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    quantifiable_target: Mapped[str | None] = mapped_column(String(500), nullable=True)
    conditions: Mapped[list] = mapped_column(JSON, default=list)  # Prerequisites

    # Tracking
    status: Mapped[str] = mapped_column(String(50), default="active")  # active, fulfilled, broken
    status_notes: Mapped[str | None] = mapped_column(Text, nullable=True)
    status_updated_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)

    confidence_score: Mapped[float] = mapped_column(default=0.0)  # NLP confidence
    is_verified: Mapped[bool] = mapped_column(default=False)  # Human verified
    metadata_: Mapped[dict] = mapped_column("metadata", JSONB, default=dict)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, default=datetime.utcnow, onupdate=datetime.utcnow
    )

    __table_args__ = (Index("ix_commitment_status", "company_id", "status"),)

    version: Mapped["DocumentVersion"] = relationship(back_populates="commitments")


class Alert(Base):
    """Alert subscription for document changes."""

    __tablename__ = "alerts"

    id: Mapped[UUID] = mapped_column(primary_key=True, default=uuid4)
    email: Mapped[str | None] = mapped_column(String(255), nullable=True)
    webhook_url: Mapped[str | None] = mapped_column(String(2000), nullable=True)
    company_id: Mapped[UUID | None] = mapped_column(ForeignKey("companies.id"), nullable=True)
    document_id: Mapped[UUID | None] = mapped_column(ForeignKey("documents.id"), nullable=True)
    min_significance: Mapped[float] = mapped_column(default=0.0)  # Only alert on significant changes
    is_active: Mapped[bool] = mapped_column(default=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)


class AlertLog(Base):
    """Log of sent alerts."""

    __tablename__ = "alert_logs"

    id: Mapped[UUID] = mapped_column(primary_key=True, default=uuid4)
    alert_id: Mapped[UUID] = mapped_column(ForeignKey("alerts.id"), index=True)
    diff_id: Mapped[UUID] = mapped_column(ForeignKey("document_diffs.id"))
    sent_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    success: Mapped[bool] = mapped_column(default=True)
    error_message: Mapped[str | None] = mapped_column(Text, nullable=True)
