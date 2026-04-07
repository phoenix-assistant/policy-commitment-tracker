"""Commitment extraction from policy documents."""

import re
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any

import spacy
import structlog
from pydantic import BaseModel

logger = structlog.get_logger()


class CommitmentType(str, Enum):
    """Types of commitments."""

    WILL = "will"  # "We will..."
    WILL_NOT = "will_not"  # "We will not..."
    MUST = "must"  # "X must..."
    SHALL = "shall"  # "X shall..."
    PROMISE = "promise"  # "We promise..."
    COMMIT = "commit"  # "We commit to..."
    ENSURE = "ensure"  # "We will ensure..."
    GUARANTEE = "guarantee"  # "We guarantee..."
    DEADLINE = "deadline"  # Contains a deadline/timeline
    THRESHOLD = "threshold"  # Contains a capability threshold
    CONDITIONAL = "conditional"  # "If X, then Y"


class CommitmentCategory(str, Enum):
    """Categories of commitments."""

    SAFETY = "safety"
    DEPLOYMENT = "deployment"
    RESEARCH = "research"
    TRANSPARENCY = "transparency"
    GOVERNANCE = "governance"
    CAPABILITY = "capability"
    PARTNERSHIP = "partnership"
    OPEN_SOURCE = "open_source"
    DATA = "data"
    OTHER = "other"


class ExtractedCommitment(BaseModel):
    """An extracted commitment from text."""

    text: str  # Original sentence/passage
    normalized_text: str  # Cleaned version
    commitment_type: CommitmentType
    category: CommitmentCategory
    confidence: float  # 0-1

    # Extracted entities
    deadline: datetime | None = None
    deadline_text: str | None = None
    quantifiable_target: str | None = None
    conditions: list[str] = field(default_factory=list)

    # Context
    section_header: str | None = None
    position_in_document: float = 0.0  # 0-1, where in doc

    def to_dict(self) -> dict[str, Any]:
        """Convert to dictionary."""
        return {
            "text": self.text,
            "normalized_text": self.normalized_text,
            "commitment_type": self.commitment_type.value,
            "category": self.category.value,
            "confidence": self.confidence,
            "deadline": self.deadline.isoformat() if self.deadline else None,
            "deadline_text": self.deadline_text,
            "quantifiable_target": self.quantifiable_target,
            "conditions": self.conditions,
            "section_header": self.section_header,
            "position_in_document": self.position_in_document,
        }


class CommitmentExtractor:
    """Extract commitments from policy documents using NLP."""

    # Patterns for commitment detection
    COMMITMENT_PATTERNS = {
        CommitmentType.WILL: [
            r"\b(we|openai|anthropic|google|meta|microsoft)\s+will\s+(?!not)",
            r"\b(the\s+company|our\s+team)\s+will\s+(?!not)",
        ],
        CommitmentType.WILL_NOT: [
            r"\b(we|openai|anthropic|google|meta|microsoft)\s+will\s+not\b",
            r"\b(we|openai|anthropic|google|meta|microsoft)\s+won'?t\b",
            r"\bnever\s+(will|deploy|release|build)",
        ],
        CommitmentType.MUST: [
            r"\b(must|required\s+to)\b",
        ],
        CommitmentType.SHALL: [
            r"\bshall\b",
        ],
        CommitmentType.PROMISE: [
            r"\b(we\s+)?promise\b",
        ],
        CommitmentType.COMMIT: [
            r"\bcommit(ted)?\s+to\b",
            r"\bcommitment\s+to\b",
        ],
        CommitmentType.ENSURE: [
            r"\b(will\s+)?ensure\b",
            r"\bguarantee(d|s)?\b",
        ],
        CommitmentType.THRESHOLD: [
            r"\bthreshold\b",
            r"\bcapability\s+level\b",
            r"\bASL[-\s]?\d\b",  # Anthropic safety levels
        ],
        CommitmentType.DEADLINE: [
            r"\bby\s+(the\s+end\s+of\s+)?\d{4}\b",
            r"\bby\s+(january|february|march|april|may|june|july|august|september|october|november|december)\b",
            r"\bwithin\s+\d+\s+(days?|weeks?|months?|years?)\b",
        ],
        CommitmentType.CONDITIONAL: [
            r"\bif\s+.+,?\s+(we\s+)?will\b",
            r"\bwhen\s+.+,?\s+(we\s+)?will\b",
            r"\bunless\b",
        ],
    }

    # Category keywords
    CATEGORY_KEYWORDS = {
        CommitmentCategory.SAFETY: [
            "safety",
            "harm",
            "dangerous",
            "risk",
            "catastrophic",
            "existential",
            "alignment",
            "control",
            "oversight",
        ],
        CommitmentCategory.DEPLOYMENT: [
            "deploy",
            "release",
            "launch",
            "ship",
            "rollout",
            "access",
            "availability",
        ],
        CommitmentCategory.RESEARCH: [
            "research",
            "study",
            "investigate",
            "publish",
            "paper",
            "findings",
        ],
        CommitmentCategory.TRANSPARENCY: [
            "transparent",
            "disclose",
            "share",
            "report",
            "communicate",
            "publish",
        ],
        CommitmentCategory.GOVERNANCE: [
            "governance",
            "board",
            "oversight",
            "accountability",
            "audit",
            "review",
        ],
        CommitmentCategory.CAPABILITY: [
            "capability",
            "AGI",
            "superintelligence",
            "threshold",
            "level",
            "ASL",
        ],
        CommitmentCategory.PARTNERSHIP: [
            "partner",
            "collaborate",
            "cooperate",
            "government",
            "regulator",
        ],
        CommitmentCategory.OPEN_SOURCE: [
            "open source",
            "open-source",
            "freely available",
            "public",
        ],
        CommitmentCategory.DATA: [
            "data",
            "privacy",
            "training",
            "dataset",
            "information",
        ],
    }

    def __init__(self, model_name: str = "en_core_web_sm"):
        """Initialize extractor with spaCy model."""
        try:
            self.nlp = spacy.load(model_name)
        except OSError:
            logger.warning("downloading_spacy_model", model=model_name)
            spacy.cli.download(model_name)
            self.nlp = spacy.load(model_name)

        # Compile regex patterns
        self.compiled_patterns = {
            ctype: [re.compile(p, re.IGNORECASE) for p in patterns]
            for ctype, patterns in self.COMMITMENT_PATTERNS.items()
        }

    def _detect_commitment_type(self, sentence: str) -> tuple[CommitmentType | None, float]:
        """Detect commitment type from sentence."""
        sentence_lower = sentence.lower()

        for ctype, patterns in self.compiled_patterns.items():
            for pattern in patterns:
                if pattern.search(sentence_lower):
                    # Higher confidence for more specific patterns
                    confidence = 0.8 if ctype in [
                        CommitmentType.WILL_NOT,
                        CommitmentType.COMMIT,
                        CommitmentType.PROMISE,
                    ] else 0.6
                    return ctype, confidence

        return None, 0.0

    def _categorize_commitment(self, text: str) -> CommitmentCategory:
        """Categorize commitment based on keywords."""
        text_lower = text.lower()
        scores = {}

        for category, keywords in self.CATEGORY_KEYWORDS.items():
            score = sum(1 for kw in keywords if kw.lower() in text_lower)
            if score > 0:
                scores[category] = score

        if scores:
            return max(scores, key=scores.get)
        return CommitmentCategory.OTHER

    def _extract_deadline(self, doc) -> tuple[datetime | None, str | None]:
        """Extract deadline from spaCy doc."""
        deadline_text = None

        # Look for DATE entities
        for ent in doc.ents:
            if ent.label_ == "DATE":
                deadline_text = ent.text
                # Try to parse common formats
                try:
                    # Handle "2024", "by 2024", etc.
                    year_match = re.search(r"\b(20\d{2})\b", ent.text)
                    if year_match:
                        year = int(year_match.group(1))
                        return datetime(year, 12, 31), deadline_text
                except Exception:
                    pass

        return None, deadline_text

    def _extract_quantifiable_target(self, text: str) -> str | None:
        """Extract quantifiable targets (numbers, percentages, etc.)."""
        patterns = [
            r"\d+%",  # Percentages
            r"\$[\d,]+(?:\.\d+)?(?:\s*(?:million|billion|M|B))?",  # Money
            r"\d+(?:\.\d+)?\s*(?:million|billion|thousand)",  # Large numbers
            r"ASL[-\s]?\d",  # Anthropic safety levels
            r"(?:level|stage|phase)\s+\d+",  # Numbered levels
        ]

        for pattern in patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                return match.group(0)

        return None

    def _extract_conditions(self, text: str) -> list[str]:
        """Extract conditional clauses."""
        conditions = []

        # "If X, then Y" patterns
        if_match = re.search(r"if\s+([^,]+),", text, re.IGNORECASE)
        if if_match:
            conditions.append(if_match.group(1).strip())

        # "Unless X" patterns
        unless_match = re.search(r"unless\s+([^,.]+)", text, re.IGNORECASE)
        if unless_match:
            conditions.append("unless " + unless_match.group(1).strip())

        # "When X" patterns
        when_match = re.search(r"when\s+([^,]+),", text, re.IGNORECASE)
        if when_match:
            conditions.append("when " + when_match.group(1).strip())

        return conditions

    def _normalize_text(self, text: str) -> str:
        """Normalize commitment text."""
        # Remove excessive whitespace
        text = re.sub(r"\s+", " ", text)
        # Remove leading/trailing whitespace
        text = text.strip()
        # Normalize quotes
        text = text.replace(""", '"').replace(""", '"')
        return text

    def extract(self, text: str) -> list[ExtractedCommitment]:
        """Extract all commitments from text."""
        doc = self.nlp(text)
        commitments = []
        total_chars = len(text)

        # Track current section header
        current_header = None

        for sent in doc.sents:
            sent_text = sent.text.strip()

            # Check if this looks like a header
            if len(sent_text) < 100 and sent_text.endswith(":"):
                current_header = sent_text.rstrip(":")
                continue

            # Detect commitment type
            commitment_type, confidence = self._detect_commitment_type(sent_text)

            if commitment_type is None:
                continue

            # Extract details
            sent_doc = self.nlp(sent_text)
            deadline, deadline_text = self._extract_deadline(sent_doc)
            quantifiable = self._extract_quantifiable_target(sent_text)
            conditions = self._extract_conditions(sent_text)
            category = self._categorize_commitment(sent_text)

            # Adjust confidence based on extracted details
            if quantifiable:
                confidence += 0.1
            if deadline:
                confidence += 0.1
            if conditions:
                confidence += 0.05

            confidence = min(1.0, confidence)

            # Calculate position in document
            position = sent.start_char / total_chars if total_chars > 0 else 0

            commitment = ExtractedCommitment(
                text=sent_text,
                normalized_text=self._normalize_text(sent_text),
                commitment_type=commitment_type,
                category=category,
                confidence=confidence,
                deadline=deadline,
                deadline_text=deadline_text,
                quantifiable_target=quantifiable,
                conditions=conditions,
                section_header=current_header,
                position_in_document=position,
            )

            commitments.append(commitment)

        logger.info("commitments_extracted", count=len(commitments))
        return commitments


def extract_commitments(text: str, model: str = "en_core_web_sm") -> list[dict[str, Any]]:
    """Convenience function to extract commitments."""
    extractor = CommitmentExtractor(model)
    commitments = extractor.extract(text)
    return [c.to_dict() for c in commitments]
